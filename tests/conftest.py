from __future__ import annotations

import asyncio
import contextlib
import tempfile
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path

import grpc
import grpc.aio
import pytest

from sorana_client import v1


@dataclass
class Conn:
    """One Connect stream on the fake engine, from the engine's side."""

    hello: v1.Hello
    context: grpc.aio.ServicerContext
    received: asyncio.Queue[v1.AgentMessage] = field(default_factory=asyncio.Queue)

    async def send(self, session_id: str, seq: int, **payload: object) -> None:
        await self.context.write(v1.EngineMessage(session_id=session_id, seq=seq, **payload))

    async def recv(self, timeout: float = 5) -> v1.AgentMessage:
        async with asyncio.timeout(timeout):
            return await self.received.get()


# A script plays one connection: it returns to end the stream with OK, or
# raises through context.abort.
Script = Callable[[Conn], Awaitable[None]]


class FakeEngine(v1.AgentServicer):
    """An in-process Agent service that runs one scripted coroutine per
    connection, so tests control exactly what the client sees."""

    def __init__(self) -> None:
        self.scripts: asyncio.Queue[Script] = asyncio.Queue()
        self.hellos: list[v1.Hello] = []
        self.features = ["resume"]

    async def Connect(self, request_iterator: object, context: grpc.aio.ServicerContext) -> None:
        first = await context.read()
        assert first.HasField("hello")
        self.hellos.append(first.hello)
        conn = Conn(first.hello, context)
        await context.write(v1.EngineMessage(hello_ack=v1.HelloAck(features=self.features, server_version="9.9.9")))

        async def pump() -> None:
            while True:
                m = await context.read()
                if m is grpc.aio.EOF:
                    return
                conn.received.put_nowait(m)

        reader = asyncio.create_task(pump())
        try:
            script = await self.scripts.get()
            await script(conn)
        finally:
            reader.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await reader


@pytest.fixture
async def engine() -> AsyncIterator[tuple[FakeEngine, grpc.aio.Channel]]:
    # A short directory keeps the socket path under the sun_path limit.
    with tempfile.TemporaryDirectory(prefix="sc-") as tmp:
        sock = Path(tmp) / "agent.sock"
        server = grpc.aio.server()
        fake = FakeEngine()
        v1.add_AgentServicer_to_server(fake, server)
        server.add_insecure_port(f"unix:{sock}")
        await server.start()
        channel = grpc.aio.insecure_channel(f"unix:{sock}")
        try:
            yield fake, channel
        finally:
            await channel.close()
            await server.stop(None)
