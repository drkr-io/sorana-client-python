from __future__ import annotations

import asyncio
from collections.abc import Callable
from pathlib import Path

import grpc
import grpc.aio
import pytest
from conftest import Conn, FakeEngine

import sorana_client
from sorana_client import Backoff, Client, FileStore, ReplacedError, SessionHandler, v1

FAST = Backoff(initial=0.01, maximum=0.05)


async def until(ok: Callable[[], bool], timeout: float = 5) -> None:
    async with asyncio.timeout(timeout):
        while not ok():
            await asyncio.sleep(0.005)


class Recorder(SessionHandler):
    """Logs every hook call into the class-level ``log``, by Session."""

    log: list[tuple[str, object]]

    async def on_message(self, msg: v1.EngineMessage) -> None:
        self.log.append((self.session.id, (msg.seq, msg.WhichOneof("payload"))))
        await super().on_message(msg)

    async def on_resume(self) -> None:
        self.log.append((self.session.id, "resume"))

    async def on_end(self) -> None:
        self.log.append((self.session.id, "end"))


def recorder() -> type[Recorder]:
    return type("Rec", (Recorder,), {"log": []})


def seen(log: list[tuple[str, object]], sid: str) -> list[object]:
    return [e for s, e in log if s == sid]


async def test_reconnect_resumes_from_last_processed_seq(engine: tuple[FakeEngine, grpc.aio.Channel]) -> None:
    fake, channel = engine
    rec = recorder()

    async def first(conn: Conn) -> None:
        await conn.send("s1", 1, session_started=v1.SessionStarted(language="en"))
        await conn.send("s2", 1, session_started=v1.SessionStarted())
        await conn.send("s1", 2, turn_started=v1.TurnStarted(turn_id="t1"))
        await until(lambda: len(rec.log) == 3)
        await conn.context.abort(grpc.StatusCode.UNAVAILABLE, "network blip")

    resumed = asyncio.Event()

    async def second(conn: Conn) -> None:
        # The engine replays from last_seq + 1; a replay that repeats a
        # message the client already handled must not reach the handler.
        await conn.send("s1", 2, turn_started=v1.TurnStarted(turn_id="t1"))
        await conn.send("s1", 3, turn_transcript=v1.TurnTranscript(turn_id="t1", text="hi", committed=True))
        resumed.set()
        await asyncio.Event().wait()

    fake.scripts.put_nowait(first)
    fake.scripts.put_nowait(second)
    async with Client(channel, rec, backoff=FAST, client_name="test", client_version="1.0.0") as client:
        await resumed.wait()
        await until(lambda: (3, "turn_transcript") in seen(rec.log, "s1"))
        assert client.features == {"resume"}
        assert client.sessions["s1"].resumed
        assert client.sessions["s1"].last_seq == 3

    first_hello, second_hello = fake.hellos
    assert list(first_hello.features) == ["resume", "call.dial"]
    assert (first_hello.client_name, first_hello.client_version) == ("test", "1.0.0")
    assert not first_hello.resume
    assert {r.session_id: r.last_seq for r in second_hello.resume} == {"s1": 2, "s2": 1}
    assert seen(rec.log, "s1") == [(1, "session_started"), (2, "turn_started"), "resume", (3, "turn_transcript")]
    assert seen(rec.log, "s2") == [(1, "session_started"), "resume"]


async def test_restart_resumes_from_file_store(engine: tuple[FakeEngine, grpc.aio.Channel], tmp_path: Path) -> None:
    fake, channel = engine
    state = tmp_path / "state" / "seq.json"
    rec = recorder()

    async def first(conn: Conn) -> None:
        await conn.send("s1", 1, session_started=v1.SessionStarted())
        await conn.send("s1", 2, turn_started=v1.TurnStarted(turn_id="t1"))
        await asyncio.Event().wait()

    fake.scripts.put_nowait(first)
    async with Client(channel, rec, store=FileStore(state), backoff=FAST):
        await until(lambda: FileStore(state).load() == {"s1": 2})
    assert state.stat().st_mode & 0o777 == 0o600

    # A new process: nothing in memory, only the file.
    rec2 = recorder()
    got = asyncio.Event()

    async def second(conn: Conn) -> None:
        await conn.send("s1", 3, turn_reopened=v1.TurnReopened(turn_id="t1", revision=1))
        got.set()
        await asyncio.Event().wait()

    fake.scripts.put_nowait(second)
    async with Client(channel, rec2, store=FileStore(state), backoff=FAST) as client:
        await got.wait()
        await until(lambda: len(rec2.log) == 2)
        assert client.sessions["s1"].resumed
    assert {r.session_id: r.last_seq for r in fake.hellos[1].resume} == {"s1": 2}
    assert seen(rec2.log, "s1") == ["resume", (3, "turn_reopened")]
    assert FileStore(state).load() == {"s1": 3}


async def test_session_gone_is_forgotten(engine: tuple[FakeEngine, grpc.aio.Channel], tmp_path: Path) -> None:
    fake, channel = engine
    store = FileStore(tmp_path / "seq.json")
    store.save("gone", 7)
    store.save("ending", 4)
    rec = recorder()

    async def first(conn: Conn) -> None:
        await conn.send(
            "gone", 0, session_error=v1.SessionError(code=v1.SESSION_ERROR_CODE_RESUME_REJECTED, ref_id="gone")
        )
        await conn.send("ending", 5, session_state=v1.SessionState(state=v1.SESSION_STATE_KIND_ENDING))
        # Terminal Response states may follow ending; they still reach the
        # handler but are no longer saved.
        await conn.send(
            "ending", 6, response_state=v1.ResponseState(response_id="r", state=v1.RESPONSE_STATE_KIND_CANCELLED)
        )
        await until(lambda: len(rec.log) == 7)
        await conn.context.abort(grpc.StatusCode.UNAVAILABLE, "blip")

    fake.scripts.put_nowait(first)
    second = asyncio.Event()

    async def again(conn: Conn) -> None:
        second.set()
        await asyncio.Event().wait()

    fake.scripts.put_nowait(again)
    async with Client(channel, rec, store=store, backoff=FAST):
        await second.wait()
    assert {r.session_id: r.last_seq for r in fake.hellos[0].resume} == {"gone": 7, "ending": 4}
    assert not fake.hellos[1].resume
    assert seen(rec.log, "gone") == ["resume", (0, "session_error"), "end"]
    assert seen(rec.log, "ending") == ["resume", (5, "session_state"), "end", (6, "response_state")]
    assert store.load() == {}


async def test_replaced_connection_stops(engine: tuple[FakeEngine, grpc.aio.Channel]) -> None:
    fake, channel = engine

    async def replaced(conn: Conn) -> None:
        await conn.context.abort(grpc.StatusCode.ABORTED, "replaced by a newer connection")

    fake.scripts.put_nowait(replaced)
    with pytest.raises(ReplacedError):
        await Client(channel, recorder(), backoff=FAST).run()


async def test_permanent_failure_raises(engine: tuple[FakeEngine, grpc.aio.Channel]) -> None:
    fake, channel = engine

    async def denied(conn: Conn) -> None:
        await conn.context.abort(grpc.StatusCode.PERMISSION_DENIED, "missing scope agent")

    fake.scripts.put_nowait(denied)
    with pytest.raises(grpc.aio.AioRpcError) as err:
        await Client(channel, recorder(), backoff=FAST).run()
    assert err.value.code() == grpc.StatusCode.PERMISSION_DENIED


async def test_handler_streams_response_and_daemon_events(engine: tuple[FakeEngine, grpc.aio.Channel]) -> None:
    fake, channel = engine
    events: list[v1.EngineMessage] = []

    async def on_event(m: v1.EngineMessage) -> None:
        events.append(m)

    class Echo(SessionHandler):
        async def on_transcript(self, t: v1.TurnTranscript) -> None:
            async with self.session.response("r1", turn_id=t.turn_id) as r:
                await r.write("héllo 👋", [v1.Expression(kind=v1.EXPRESSION_KIND_NONVERBAL, value="laugh", offset=6)])
                await r.write(" there")

    sent: list[v1.AgentMessage] = []
    done = asyncio.Event()

    async def script(conn: Conn) -> None:
        await conn.send(
            "", 0, provider_health=v1.ProviderHealth(kind=v1.PROVIDER_KIND_TTS, state=v1.PROVIDER_HEALTH_STATE_HEALTHY)
        )
        await conn.send("s1", 1, turn_transcript=v1.TurnTranscript(turn_id="t1", text="x", committed=True))
        for _ in range(4):
            sent.append(await conn.recv())
        done.set()
        await asyncio.Event().wait()

    fake.scripts.put_nowait(script)
    async with Client(channel, Echo, on_event=on_event, backoff=FAST):
        await done.wait()
        await until(lambda: len(events) == 1)

    assert [m.session_id for m in sent] == ["s1"] * 4
    assert [m.WhichOneof("payload") for m in sent] == [
        "response_start",
        "response_delta",
        "response_delta",
        "response_done",
    ]
    assert sent[0].response_start.turn_id == "t1"
    d1, d2 = sent[1].response_delta, sent[2].response_delta
    # "héllo 👋" is 7 code points; the waving hand is one, not two.
    assert (d1.offset, d1.text, d2.offset, d2.text) == (0, "héllo 👋", 7, " there")
    assert [(e.value, e.offset) for e in d1.expressions] == [("laugh", 6)]
    assert events[0].provider_health.kind == v1.PROVIDER_KIND_TTS


async def test_send_while_disconnected_raises(engine: tuple[FakeEngine, grpc.aio.Channel]) -> None:
    _, channel = engine
    client = Client(channel, recorder())
    with pytest.raises(sorana_client.NotConnectedError):
        await client.send(v1.AgentMessage(session_id="s1", session_hangup=v1.SessionHangup()))
