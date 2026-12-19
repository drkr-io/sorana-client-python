from __future__ import annotations

import pytest
from google.protobuf.message import Message

from sorana_client import NotConnectedError, ResponseWriter, v1


class FakeSession:
    def __init__(self, connected: bool = True) -> None:
        self.sent: list[Message] = []
        self.connected = connected

    async def send(self, payload: Message) -> None:
        if not self.connected:
            raise NotConnectedError("not connected")
        self.sent.append(payload)


def writer(session: FakeSession, **kw: object) -> ResponseWriter:
    return ResponseWriter(session, "r1", **kw)  # type: ignore[arg-type]


async def test_offsets_count_code_points() -> None:
    s = FakeSession()
    async with writer(s, turn_id="t1", priority=v1.RESPONSE_PRIORITY_NOTIFICATION, ttl_ms=500) as r:
        # 𝄞 (U+1D11E) is two UTF-16 units and four UTF-8 bytes, one code point.
        await r.write("a𝄞")
        await r.write("")
        await r.write("ž", [v1.Expression(kind=v1.EXPRESSION_KIND_PAUSE, offset=1)])
        assert (r.offset, r.text) == (3, "a𝄞ž")

    start, d1, d2, done = s.sent
    assert start == v1.ResponseStart(
        response_id="r1", turn_id="t1", priority=v1.RESPONSE_PRIORITY_NOTIFICATION, ttl_ms=500
    )
    assert (d1.offset, d1.text, d2.offset, d2.text) == (0, "a𝄞", 2, "ž")
    # Expression offsets become offsets into the full text.
    assert [(e.kind, e.offset) for e in d2.expressions] == [(v1.EXPRESSION_KIND_PAUSE, 3)]
    assert done == v1.ResponseDone(response_id="r1")


async def test_resend_repeats_text_from_offset() -> None:
    s = FakeSession()
    r = writer(s)
    await r.start()
    await r.write("one ", [v1.Expression(kind=v1.EXPRESSION_KIND_EMOTION, value="calm", offset=0)])
    await r.write("two")
    await r.resend(2)
    await r.resend(7)  # nothing after the end: no message
    assert s.sent[-1] == v1.ResponseDelta(response_id="r1", offset=2, text="e two")
    assert len(s.sent) == 4
    with pytest.raises(ValueError, match="outside"):
        await r.resend(8)


async def test_expression_outside_chunk_is_rejected() -> None:
    r = writer(FakeSession())
    await r.start()
    with pytest.raises(ValueError, match="outside"):
        await r.write("ab", [v1.Expression(kind=v1.EXPRESSION_KIND_PAUSE, offset=3)])
    assert r.offset == 0


async def test_exception_cancels() -> None:
    s = FakeSession()
    with pytest.raises(RuntimeError, match="llm failed"):
        async with writer(s) as r:
            await r.write("partial")
            raise RuntimeError("llm failed")
    assert s.sent[-1] == v1.ResponseCancel(response_id="r1")
    assert r.finished


async def test_exception_while_disconnected_keeps_original_error() -> None:
    s = FakeSession()
    with pytest.raises(RuntimeError, match="boom"):
        async with writer(s):
            s.connected = False
            raise RuntimeError("boom")


async def test_writes_after_done_fail() -> None:
    r = writer(FakeSession())
    with pytest.raises(RuntimeError, match="not started"):
        await r.write("x")
    await r.start()
    await r.done()
    with pytest.raises(RuntimeError, match="already finished"):
        await r.write("x")
