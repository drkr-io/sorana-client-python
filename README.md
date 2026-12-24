# Sorana for Python

Connect an asyncio agent to Sorana, receive live transcripts, and stream replies while the engine handles speech, playback, and interruptions.

[Engine](https://github.com/drkr-io/sorana) · [Go client](https://github.com/drkr-io/sorana-client-go) · [Hermes plugin](https://github.com/drkr-io/sorana-hermes)

## Try a call

The [engine quickstart](https://github.com/drkr-io/sorana/blob/main/docs/quickstart.md) walks you through a scripted call without a microphone or paid speech providers. The Python client connects to a running Sorana daemon; it doesn't start one.

You'll need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). Install from source; there's no PyPI release yet.

```sh
git clone https://github.com/drkr-io/sorana-client-python.git
cd sorana-client-python
uv sync --locked
```

With the daemon running on its default Unix socket, start the [echo agent](examples/echo.py):

```sh
uv run python examples/echo.py --state echo-state.json --attach-fake
```

For a custom socket, add `--socket /path/to/agent.sock`. Attaching a fake call requires the daemon's fake transport and the `call-control` scope. Look for `connected` and `attached` in the JSON output. With a scripted fake speech recognizer, you'll see transcript events and the echo agent's response states. The example prints message payloads, including transcript text, so use synthetic data.

To try resume, press Ctrl-C and restart within the daemon's grace period (30 seconds by default). Keep the same state file and socket, but **omit `--attach-fake`** so you don't start a second call:

```sh
uv run python examples/echo.py --state echo-state.json
```

## Add Sorana to your agent

From your own uv project, add the Git source directly:

```sh
uv add 'sorana-client @ git+https://github.com/drkr-io/sorana-client-python.git'
```

The distribution is `sorana-client`; import it as `sorana_client`. It includes the `sorana.v1` protocol types and depends on `grpcio>=1.84,<1.87` and `protobuf>=5.29,<6.34`. You don't need Go or a Protobuf compiler to use it.

Save this as `agent.py` and run `uv run python agent.py` **instead of** the echo agent. It waits for calls and repeats only committed transcripts, not interim guesses.

```python
import asyncio

import sorana_client
from sorana_client import v1


class Echo(sorana_client.SessionHandler):
    async def on_transcript(self, turn: v1.TurnTranscript) -> None:
        if turn.committed and turn.text:
            await self.session.say(turn.text, turn_id=turn.turn_id)


async def main() -> None:
    async with sorana_client.unix_channel() as channel:
        client = sorana_client.Client(channel, Echo)
        await client.run()


if __name__ == "__main__":
    asyncio.run(main())
```

### Stream a reply

Use `say()` when you already have the full reply. For incremental output, pass each text chunk to a `ResponseWriter` as it arrives:

```python
from collections.abc import AsyncIterable


async def reply(session: sorana_client.Session, turn_id: str, chunks: AsyncIterable[str]) -> None:
    async with session.response(turn_id=turn_id) as response:
        async for chunk in chunks:
            await response.write(chunk)
```

The writer sends `response.start` on entry, `response.done` on success, and `response.cancel` if the block raises. `done` means the text is complete, not that the caller heard it. Use `on_response_state` and `on_delivery_report` to track playback.

- `session.response()` also accepts `response_id`, `priority`, `ttl_ms`, and `filler`. The client generates an ID if you omit it.
- `write(text, expressions=())` tracks offsets in Unicode code points, like Python's `len(str)`. Expression offsets are relative to the current chunk. Include spaces where you want them.
- While the writer is open, `resend(offset)` resends text from that offset without repeating expressions. The engine ignores text it already has.

**Keep handlers short.** Each call gets its own `SessionHandler`. Calls run concurrently, but a handler processes its messages one at a time in sequence order. Awaiting a slow model inside `on_transcript` delays interruption events for that call. The [echo example](examples/echo.py) shows how to track background reply tasks, cancel them in `on_end`, and distinguish revisions of a reopened turn.

## Connections and events

Choose a channel inside your event loop:

| Channel | Configuration |
| --- | --- |
| `unix_channel(path=None)` | The daemon checks your UID. Defaults to `$XDG_RUNTIME_DIR/sorana/agent.sock` on Linux and `~/.sorana/run/agent.sock` on macOS. Pass a path explicitly if `XDG_RUNTIME_DIR` isn't set on Linux. |
| `mtls_channel(address, ca_file=…, cert_file=…, key_file=…, server_name=None)` | Use `host:port` and PEM files for the daemon CA, client certificate chain, and private key. The TLS 1.3 listener identifies you by the client certificate's URI SAN. Set `server_name` if the daemon certificate names a different host. |

Both channels use a 20-second keepalive interval. `Client` opens one bidirectional `Agent.Connect` stream for all calls. The initial `Hello` advertises `resume` and `call.dial`; `client.features` contains the features both sides agreed on after `HelloAck`.

Use `await client.run()` to serve in the foreground. To perform other work on the same connection, use `async with sorana_client.Client(channel, Echo) as client:` and `await client.wait_connected()` inside the block before sending requests.

- **Per call:** `on_message` dispatches to [typed hooks](src/sorana_client/session.py) such as `on_started`, `on_transcript`, and `on_error`. If you override it for logging, call `await super().on_message(msg)` to keep dispatch working. Unknown payloads are ignored.
- **Call controls:** `self.session` provides `accept()`, `reject()`, `hangup()`, `set_language()`, `hold()`, `release()`, `pause()`, `resume_playback()`, `stop()`, `react()`, and `reaction_policy()`. Use `send(payload)` for other `AgentMessage` payloads from `sorana_client.v1`.
- **Daemon events:** Pass `on_event` to `Client` for messages without a session ID. Health events also reach `on_engine_health` and `on_provider_health` if supplied.

## Disconnects and restarts

On a transient failure, the client reconnects with backoff and requests events after the last processed sequence number for each live session. It drops replayed messages already queued in the same process. `on_resume` runs before replay; if the engine rejects resume, expect `on_error` with `RESUME_REJECTED` or `SESSION_UNKNOWN`, then `on_end`.

The default `MemoryStore` covers reconnects. For process restarts, pass `store=sorana_client.FileStore("agent-state.json")` to `Client`, or implement `SeqStore`. The file stores sequence numbers, not your conversation history or background tasks. The client updates the checkpoint after handling each message. A crash before that update can cause redelivery, so make external actions idempotent.

Sends while disconnected raise `NotConnectedError`. The engine cancels responses whose text was incomplete; use replayed `response.state` events rather than retrying old text. A new connection with the same identity replaces the old one. The old client's `run()` raises `ReplacedError` instead of reconnecting.

## Place a Matrix call

When the daemon has Matrix configured, check for `call.dial` in `client.features`. Supply exactly one destination: `matrix_user` for an existing direct room or `matrix_room` for an allow-listed room.

```python
async def call(client: sorana_client.Client, user: str, request_id: str) -> None:
    dial = await client.dial(matrix_user=user, language="en", idempotency_key=request_id)
    if not dial.ringing:
        print(v1.CallDialOutcome.Name(dial.outcome), dial.result.message)
        return
    result = await dial.wait()
    if isinstance(result, sorana_client.Session):
        print("Answered:", result.id)
    else:
        print(v1.SessionStateReason.Name(result))
```

`dial()` returns the initial outcome: `RINGING`, `REFUSED`, `ALREADY_IN_CALL`, or `ERROR`. Only call `wait()` for a ringing call. It returns the session on answer or the reason ringing ended, such as a timeout or decline. The normal handler receives `session.started`; `session.dial` links back to the dial. Use `await dial.hangup()` to stop ringing or end an answered call.

Choose a unique request ID per call. If the connection drops before the initial result, retry with the **same** key after reconnecting. The engine remembers results for 10 minutes. A ringing call survives reconnects; `wait()` raises `DialLostError` if the engine no longer knows it.

## Attach an existing call

Use the separate `CallControl` service for transport integration. It requires the `call-control` scope and a connected agent. Media keys go through this service, not the conversation stream.

```python
calls = sorana_client.CallControl(channel)
session_id = await calls.attach(join_descriptor, metadata={"room": room_id})
await calls.update_keys(session_id, media_keys)
await calls.detach(session_id)
```

`attach()` takes a `v1.JoinDescriptor` and passes metadata through to the agent. `update_keys()` replaces the key set with the supplied `v1.MediaKey` values. Detach when the call ends. For tests, `sorana_client.fake_join()` builds an unencrypted fake descriptor.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for checks, integration tests, and stub regeneration. Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

[Apache License 2.0](LICENSE)
