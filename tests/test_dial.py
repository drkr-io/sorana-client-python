from __future__ import annotations

import asyncio

import grpc
import grpc.aio
import pytest
from conftest import Conn, FakeEngine
from test_client import FAST, recorder, seen, until

from sorana_client import Client, NotConnectedError, SoranaError, v1

Engine = tuple[FakeEngine, grpc.aio.Channel]


def dialing(fake: FakeEngine) -> FakeEngine:
    fake.features = ["resume", "call.dial"]
    return fake


async def ring(conn: Conn, session_id: str = "s9") -> v1.CallDial:
    """Answers the next call.dial with ringing under session_id."""
    m = await conn.recv()
    assert m.WhichOneof("payload") == "call_dial"
    assert not m.session_id
    await conn.send(
        session_id,
        0,
        call_dial_result=v1.CallDialResult(
            idempotency_key=m.call_dial.idempotency_key, outcome=v1.CALL_DIAL_OUTCOME_RINGING
        ),
    )
    return m.call_dial


async def test_dial_answered_gives_the_session(engine: Engine) -> None:
    fake, channel = engine
    dialing(fake)
    rec = recorder()
    dials: list[v1.CallDial] = []

    async def script(conn: Conn) -> None:
        dials.append(await ring(conn))
        await conn.send("s9", 1, session_started=v1.SessionStarted(language="sk"))
        await asyncio.Event().wait()

    fake.scripts.put_nowait(script)
    async with Client(channel, rec, backoff=FAST) as client:
        await client.wait_connected()
        d = await client.dial(matrix_user="@alice:example.org", language="sk", idempotency_key="k1")
        assert (d.ringing, d.session_id, d.result.idempotency_key) == (True, "s9", "k1")
        session = await d.wait(timeout=5)
        assert session is client.sessions["s9"]
        assert session.dial is d
        await until(lambda: len(rec.log) == 1)

    (req,) = dials
    assert (req.idempotency_key, req.WhichOneof("destination"), req.matrix_user, req.language) == (
        "k1",
        "matrix_user",
        "@alice:example.org",
        "sk",
    )
    # The handler sees the Session from session.started on, as for any call.
    assert seen(rec.log, "s9") == [(1, "session_started")]


async def test_hangup_while_ringing_ends_with_reason(engine: Engine) -> None:
    fake, channel = engine
    dialing(fake)
    rec = recorder()

    async def script(conn: Conn) -> None:
        await ring(conn)
        hangup = await conn.recv()
        assert (hangup.session_id, hangup.WhichOneof("payload")) == ("s9", "session_hangup")
        await conn.send(
            "s9",
            0,
            session_state=v1.SessionState(
                state=v1.SESSION_STATE_KIND_ENDING, reason=v1.SESSION_STATE_REASON_AGENT_HANGUP
            ),
        )
        await asyncio.Event().wait()

    fake.scripts.put_nowait(script)
    async with Client(channel, rec, backoff=FAST) as client:
        await client.wait_connected()
        d = await client.dial(matrix_room="!room:example.org")
        await d.hangup()
        assert await d.wait(timeout=5) == v1.SESSION_STATE_REASON_AGENT_HANGUP
        assert d.done
        # An unanswered call never becomes a Session.
        assert "s9" not in client.sessions
    assert rec.log == []


async def test_refused_dial_does_not_ring(engine: Engine) -> None:
    fake, channel = engine
    dialing(fake)

    async def script(conn: Conn) -> None:
        m = await conn.recv()
        await conn.send(
            "",
            0,
            call_dial_result=v1.CallDialResult(
                idempotency_key=m.call_dial.idempotency_key,
                outcome=v1.CALL_DIAL_OUTCOME_REFUSED,
                message="no direct room",
            ),
        )
        await asyncio.Event().wait()

    fake.scripts.put_nowait(script)
    async with Client(channel, recorder(), backoff=FAST) as client:
        await client.wait_connected()
        d = await client.dial(matrix_user="@stranger:example.org")
        assert (d.ringing, d.outcome, d.result.message, d.session_id) == (
            False,
            v1.CALL_DIAL_OUTCOME_REFUSED,
            "no direct room",
            "",
        )
        with pytest.raises(RuntimeError, match="REFUSED"):
            await d.wait()


async def test_same_key_shares_one_dial(engine: Engine) -> None:
    fake, channel = engine
    dialing(fake)
    sent: list[v1.AgentMessage] = []

    async def script(conn: Conn) -> None:
        sent.append(await conn.recv())
        await asyncio.sleep(0.05)  # both callers are waiting by now
        await conn.send(
            "s9",
            0,
            call_dial_result=v1.CallDialResult(idempotency_key="k", outcome=v1.CALL_DIAL_OUTCOME_RINGING),
        )
        with pytest.raises(TimeoutError):
            sent.append(await conn.recv(timeout=0.2))
        await asyncio.Event().wait()

    fake.scripts.put_nowait(script)
    async with Client(channel, recorder(), backoff=FAST) as client:
        await client.wait_connected()
        a, b = await asyncio.gather(
            client.dial(matrix_user="@a:example.org", idempotency_key="k"),
            client.dial(matrix_user="@a:example.org", idempotency_key="k"),
        )
        assert a is b
        # A retry while it rings returns the ringing dial without a request.
        assert await client.dial(matrix_user="@a:example.org", idempotency_key="k") is a
        await asyncio.sleep(0.3)
    assert len(sent) == 1


async def test_ringing_dial_survives_reconnect(engine: Engine) -> None:
    fake, channel = engine
    dialing(fake)
    lost = asyncio.Event()

    async def first(conn: Conn) -> None:
        await ring(conn)
        # A second dial's result is lost with the connection.
        await conn.recv()
        await conn.context.abort(grpc.StatusCode.UNAVAILABLE, "blip")

    async def second(conn: Conn) -> None:
        # The ringing call is resumed, so the engine keeps ringing it.
        assert {r.session_id: r.last_seq for r in conn.hello.resume} == {"s9": 0}
        await lost.wait()
        await conn.send(
            "s9",
            0,
            session_state=v1.SessionState(
                state=v1.SESSION_STATE_KIND_ENDING, reason=v1.SESSION_STATE_REASON_RING_TIMEOUT
            ),
        )
        await asyncio.Event().wait()

    fake.scripts.put_nowait(first)
    fake.scripts.put_nowait(second)
    async with Client(channel, recorder(), backoff=FAST) as client:
        await client.wait_connected()
        d = await client.dial(matrix_user="@a:example.org")
        with pytest.raises(NotConnectedError):
            await client.dial(matrix_user="@b:example.org", timeout=5)
        lost.set()
        assert await d.wait(timeout=5) == v1.SESSION_STATE_REASON_RING_TIMEOUT


async def test_dial_needs_the_feature_and_one_destination(engine: Engine) -> None:
    fake, channel = engine

    async def script(conn: Conn) -> None:
        await asyncio.Event().wait()

    fake.scripts.put_nowait(script)
    async with Client(channel, recorder(), backoff=FAST) as client:
        await client.wait_connected()
        with pytest.raises(ValueError, match="exactly one"):
            await client.dial(matrix_user="@a:b", matrix_room="!r:b")
        with pytest.raises(ValueError, match="exactly one"):
            await client.dial()
        # This engine has no Matrix, so it does not offer call.dial.
        with pytest.raises(SoranaError, match=r"call\.dial"):
            await client.dial(matrix_user="@a:b")


async def test_health_hooks(engine: Engine) -> None:
    fake, channel = engine
    engine_health: list[v1.EngineHealth] = []
    provider_health: list[v1.ProviderHealth] = []
    events: list[str] = []

    async def on_engine_health(m: v1.EngineHealth) -> None:
        engine_health.append(m)

    async def on_provider_health(m: v1.ProviderHealth) -> None:
        provider_health.append(m)

    async def on_event(m: v1.EngineMessage) -> None:
        events.append(m.WhichOneof("payload") or "")

    async def script(conn: Conn) -> None:
        await conn.send(
            "",
            0,
            engine_health=v1.EngineHealth(
                component=v1.HEALTH_COMPONENT_LOCAL_INFERENCE, state=v1.HEALTH_STATE_DEGRADED, detail="energy VAD"
            ),
        )
        await conn.send(
            "",
            0,
            provider_health=v1.ProviderHealth(
                kind=v1.PROVIDER_KIND_ASR, provider="asr", state=v1.PROVIDER_HEALTH_STATE_EXHAUSTED, cooldown_ms=1000
            ),
        )
        await asyncio.Event().wait()

    fake.scripts.put_nowait(script)
    async with Client(
        channel,
        recorder(),
        on_event=on_event,
        on_engine_health=on_engine_health,
        on_provider_health=on_provider_health,
        backoff=FAST,
    ):
        await until(lambda: len(events) == 2)
    assert [(h.component, h.state, h.detail) for h in engine_health] == [
        (v1.HEALTH_COMPONENT_LOCAL_INFERENCE, v1.HEALTH_STATE_DEGRADED, "energy VAD")
    ]
    assert [(h.kind, h.state, h.cooldown_ms) for h in provider_health] == [
        (v1.PROVIDER_KIND_ASR, v1.PROVIDER_HEALTH_STATE_EXHAUSTED, 1000)
    ]
    assert events == ["engine_health", "provider_health"]
