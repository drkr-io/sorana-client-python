"""Echo agent: repeats every committed user Turn back to the caller.

Connects to the Sorana daemon over its Unix socket (or mTLS), resumes the
Sessions recorded in a state file, streams each echo word by word as an
LLM would, and prints every engine message it handles as one JSON line on
stdout.

    python examples/echo.py --state ~/.local/state/sorana-echo.json
    python examples/echo.py --attach-fake   # also start a fake:// call

Stop it with Ctrl-C; restart it with the same --state file within the
daemon's Grace window (default 30 s) and it picks its calls up where it
left them.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import logging
import signal
import sys
from typing import Any

from google.protobuf import json_format

import sorana_client
from sorana_client import v1


def emit(event: str, **fields: Any) -> None:
    print(json.dumps({"event": event, **fields}), flush=True)


class Echo(sorana_client.SessionHandler):
    word_delay = 0.0

    def __init__(self, session: sorana_client.Session) -> None:
        super().__init__(session)
        self._replies: set[asyncio.Task[None]] = set()

    async def on_message(self, msg: v1.EngineMessage) -> None:
        emit(
            "message",
            session=msg.session_id,
            seq=msg.seq,
            kind=msg.WhichOneof("payload"),
            payload=json_format.MessageToDict(getattr(msg, msg.WhichOneof("payload") or "", msg)),
        )
        await super().on_message(msg)

    async def on_resume(self) -> None:
        emit("resume", session=self.session.id, last_seq=self.session.last_seq)
        with contextlib.suppress(sorana_client.NotConnectedError):
            await self.session.say("Sorry, I was cut off. I'm back.", response_id=f"back-{self.session.last_seq}")

    async def on_transcript(self, t: v1.TurnTranscript) -> None:
        if not t.committed or not t.text:
            return
        # Reply in the background, as an LLM would, so the Session's later
        # events (an interruption, say) are handled while the reply streams.
        task = asyncio.create_task(self.reply(t))
        self._replies.add(task)
        task.add_done_callback(self._replies.discard)

    async def reply(self, t: v1.TurnTranscript) -> None:
        # One Response per committed revision: a reopened Turn commits again.
        rid = f"echo-{t.turn_id}" if t.revision <= 1 else f"echo-{t.turn_id}.{t.revision}"
        with contextlib.suppress(sorana_client.NotConnectedError):
            await self.stream(rid, t)

    async def stream(self, rid: str, t: v1.TurnTranscript) -> None:
        async with self.session.response(rid, turn_id=t.turn_id) as r:
            words = t.text.split(" ")
            for i, word in enumerate(words):
                await r.write(word if i == 0 else " " + word)
                if self.word_delay:
                    await asyncio.sleep(self.word_delay)

    async def on_end(self) -> None:
        for task in self._replies:
            task.cancel()
        emit("end", session=self.session.id)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--socket", help="daemon agent socket (default: the daemon's default path)")
    p.add_argument("--address", help="host:port of the daemon's mTLS listener instead of the socket")
    p.add_argument("--ca", help="CA file that verifies the daemon (mTLS)")
    p.add_argument("--cert", help="client certificate chain (mTLS)")
    p.add_argument("--key", help="client private key (mTLS)")
    p.add_argument("--server-name", help="name to verify in the daemon's certificate (mTLS)")
    p.add_argument("--state", help="file that keeps each Session's last seq, for resume across restarts")
    p.add_argument("--attach-fake", action="store_true", help="attach a fake:// call once connected")
    p.add_argument("--word-delay", type=float, default=0.1, help="seconds between streamed words")
    return p.parse_args()


async def main() -> None:
    args = parse_args()
    logging.basicConfig(level=logging.INFO, stream=sys.stderr)
    if args.address:
        channel = sorana_client.mtls_channel(
            args.address, ca_file=args.ca, cert_file=args.cert, key_file=args.key, server_name=args.server_name
        )
    else:
        channel = sorana_client.unix_channel(args.socket)
    store = sorana_client.FileStore(args.state) if args.state else sorana_client.MemoryStore()
    Echo.word_delay = args.word_delay

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)

    async with channel, sorana_client.Client(channel, Echo, store=store, client_name="sorana-echo") as client:
        await client.wait_connected()
        emit("connected", features=sorted(client.features), resumed=sorted(store.load()))
        if args.attach_fake:
            sid = await sorana_client.CallControl(channel).attach(sorana_client.fake_join())
            emit("attached", session=sid)
        await stop.wait()


if __name__ == "__main__":
    asyncio.run(main())
