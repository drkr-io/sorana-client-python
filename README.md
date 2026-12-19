# sorana-client

Asyncio client for [Sorana](https://github.com/drkr-io/sorana)'s `sorana.v1` agent protocol. Sorana is a real-time conversational voice engine. Your agent keeps its own reasoning, and Sorana handles the voice side: turn-taking, interruption, playback and speech providers.

The client behaves like the reference Go client ([sorana-client-go](https://github.com/drkr-io/sorana-client-go)). It provides:

- a connection over the daemon's Unix socket, or over mutual TLS to its remote listener;
- Hello with feature negotiation, and HelloAck;
- routing of the multiplexed stream to one handler per Session, in seq order;
- `last_seq` resume after a dropped connection or a client restart, with pluggable persistence;
- a Response writer that tracks code-point offsets;
- a CallControl client (Attach, Detach, UpdateKeys);
- an echo agent example.

## Install

Python 3.11 or newer.

```sh
uv pip install sorana-client
```

Runtime dependencies are `grpcio==1.84.*` and `protobuf>=5.29,<6.34` (any protobuf from 5.29 through 6.33). The generated stubs are protobuf 5.29.0 gencode, which every runtime in that range accepts.

## Use

```python
import asyncio
import sorana_client
from sorana_client import v1


class Echo(sorana_client.SessionHandler):
    async def on_transcript(self, t: v1.TurnTranscript) -> None:
        if not t.committed:
            return
        async with self.session.response(turn_id=t.turn_id) as r:
            for word in t.text.split():
                await r.write(word + " ")  # offsets are tracked for you


async def main() -> None:
    channel = sorana_client.unix_channel()  # $XDG_RUNTIME_DIR/sorana/agent.sock
    store = sorana_client.FileStore("echo-state.json")
    async with channel, sorana_client.Client(channel, Echo, store=store) as client:
        await client.wait_connected()
        await asyncio.Event().wait()


asyncio.run(main())
```

### Connecting

- **`unix_channel(path=None)`** connects over the daemon's agent socket. The daemon identifies you by your UID. The default path is `$XDG_RUNTIME_DIR/sorana/agent.sock` on Linux and `~/.sorana/run/agent.sock` on macOS.
- **`mtls_channel(address, ca_file=, cert_file=, key_file=, server_name=None)`** connects to the daemon's TLS 1.3 remote listener. The daemon identifies you by the exact URI SAN of your client certificate.

Both channels send keepalive pings every 20 s. The daemon accepts client pings at intervals of 10 s or more.

### Sessions and handlers

`Client(channel, handler_factory, store=..., on_event=...)` opens `Agent.Connect`. It sends Hello with the `resume` and `call.dial` features, waits for HelloAck, then routes each engine message by `session_id`:

- **Session messages.** For every Session the client builds one handler with `handler_factory(session)`, usually your `SessionHandler` subclass. Each Session's messages reach its handler one at a time and in seq order. Different Sessions run concurrently.
- **Hooks.** `SessionHandler.on_message` dispatches to typed hooks such as `on_started`, `on_transcript`, `on_response_state`, `on_delivery_report` and `on_error`. It ignores payloads it does not know, as the protocol requires.
- **Lifecycle.** `on_resume` runs when the Session is resumed on a new connection. `on_end` runs once the Session reports state `ending` or a session-gone error.
- **Daemon-wide messages.** Messages with an empty `session_id`, such as `provider.health`, go to `on_event`. `engine.health` and `provider.health` also go to the `on_engine_health` and `on_provider_health` callbacks, if you pass them to `Client`.

A `Session` sends requests on behalf of its call: `response(...)`, `say(text)`, `accept()`, `reject()`, `hangup()`, `set_language()`, `hold()`, `release()`, `pause()`, `resume_playback()`, `stop()`, `react()`, `reaction_policy()`. For anything else, `send(payload)` wraps any `AgentMessage` payload. While the client is disconnected, sends raise `NotConnectedError`. The engine has already cancelled any Response whose text was not done, so there is nothing to retry. Act on the replayed `response.state` instead.

### Outbound calls

When the daemon has Matrix configured, it offers the `call.dial` feature, and `client.dial(...)` places a call:

```python
dial = await client.dial(matrix_user="@alice:example.org", language="en")
if dial.ringing:
    answered = await dial.wait()  # a Session, or the reason the ringing ended
    if isinstance(answered, sorana_client.Session):
        ...  # its handler got session.started as usual; answered.dial is this Dial
else:
    print(sorana_client.v1.CallDialOutcome.Name(dial.outcome), dial.result.message)
```

- **Destination.** Pass exactly one of `matrix_user` (reached through the existing direct room) or `matrix_room` (an allow-listed room).
- **Result.** `dial()` returns once the engine answers with `call.dial_result`. Its outcome is `RINGING`, `REFUSED`, `ALREADY_IN_CALL` or `ERROR`.
- **Ringing.** `wait()` returns the Session when the callee answers. Otherwise it returns the `SessionStateReason` the ringing ended with: `RING_TIMEOUT`, `CALL_DECLINED`, `AGENT_HANGUP`, `CALL_ENDED` or `MEMBERSHIP_EXPIRED`. `dial.hangup()` stops the ringing.
- **Retries.** If the connection drops before the result arrives, `dial()` raises `NotConnectedError`. Retry with the same `idempotency_key`: the engine answers a known key with the first dial's result and places no second call. A ringing call is kept across reconnects.

### Resume

The client saves a Session's `seq` after its handler returns for that message. When the stream drops (status UNAVAILABLE and similar), the client reconnects with backoff and resumes every live Session from its last processed seq. The daemon replays what came after that seq, then sends new messages. Replayed messages that the client still holds are dropped, so within one process each message reaches the handler once.

- **Persistence.** `FileStore(path)` keeps the last seqs in a JSON file that is rewritten atomically. A restarted client therefore resumes the Sessions of the previous process, as long as it comes back within the daemon's Grace window (30 s by default).
- **Delivery guarantee.** Delivery across a restart is at least once: a message whose handler finished just before a crash can arrive again.
- **Default store.** `MemoryStore`, the default, resumes across reconnects only.
- **Custom stores.** Implement `SeqStore` to keep the seqs elsewhere.
- **Failed resume.** If the daemon cannot resume a Session, the handler gets `session.error` with `RESUME_REJECTED` or `SESSION_UNKNOWN`, then `on_end`.
- **Replaced connection.** A newer connection of the same Principal replaces this one. `run()` then raises `ReplacedError` instead of fighting over the Sessions.

### Responses

`session.response(response_id=None, turn_id="", priority=..., ttl_ms=0, filler=False)` returns a `ResponseWriter`:

- **Start and finish.** Used as `async with`, it sends `response.start` on entry. On exit it sends `response.done`, or `response.cancel` if the block raised.
- **Offsets.** `write(text, expressions=())` sends one `response.delta` at the current offset. Offsets count Unicode code points, the same as `len()` on a Python `str`, so emoji and other non-BMP characters are counted correctly. Expression offsets are relative to the start of that `text`.
- **Resending.** `resend(offset)` sends the written text from `offset` on again. Use it after a `TEXT_LIMIT` rejection, for example. The engine ignores text it already has.

### CallControl

```python
calls = sorana_client.CallControl(channel)  # needs the call-control scope
sid = await calls.attach(join_descriptor, metadata={"room": "..."})
await calls.update_keys(sid, [v1.MediaKey(participant_identity="@a:b", index=0, key=key)])
await calls.detach(sid)
```

`fake_join()` builds a Join descriptor for the daemon's fake transport, for use in tests and demos.

The protocol types are in `sorana_client.v1`, for example `v1.ResponseStart` and `v1.RESPONSE_STATE_KIND_COMPLETED`.

## Echo agent

`examples/echo.py` echoes each committed Turn back word by word and prints every message it handles as a JSON line. Start a daemon with the fake providers, then:

```sh
uv run python examples/echo.py --socket /path/to/agent.sock --state /tmp/echo.json --attach-fake
```

With `--attach-fake` the agent attaches a `fake://` call after connecting. If the daemon's fake ASR has a `script`, the call speaks it, and the agent echoes each line. Kill the agent and start it again with the same `--state`: it resumes the call, gets the messages it missed, and says it is back.

## Development

The project uses [uv](https://docs.astral.sh/uv/).

```sh
uv sync
uv run ruff check . && uv run ruff format --check .
uv run pytest
```

The integration tests (`-m integration`) build the daemon from an engine checkout with `go build ./cmd/sorana`. They configure it with the fake providers and a scripted fake ASR. Then they run the echo agent through a conversation and a restart with resume, over the Unix socket, and run a conversation over mTLS. The engine checkout is `../sorana` by default; set `SORANA_ENGINE_DIR` to use another, or `SORANA_BIN` to use a daemon binary you have already built. The tests are skipped when Go or the checkout is missing.

### Regenerating the stubs

The stubs in `src/sorana_client/_gen` are generated with [buf](https://buf.build) from the engine's `proto/` directory, at the commit recorded in `ENGINE_COMMIT`. The engine has no release tag yet. They are never hand-copied or hand-edited. To regenerate them, you need Go (which runs buf) and uv:

```sh
scripts/generate.sh                        # engine clone at ../sorana
ENGINE_GIT=/path/to/sorana/.git scripts/generate.sh
```

`buf.gen.yaml` runs local plugins only, so you need no BSR login or network access beyond package downloads:

- **Messages and type stubs** come from the protoc bundled with `grpcio-tools==1.71.0`. Its output is protobuf 5.29.0 gencode, which is what keeps the `protobuf>=5.29` floor.
- **gRPC stubs** come from `grpcio-tools==1.84.0`, matching the `grpcio==1.84.*` pin. A small wrapper, `scripts/protoc_gen_grpc_python.py`, runs it because grpcio-tools ships no plugin executable.

To move to a newer engine revision, write its commit to `ENGINE_COMMIT` and rerun the script. If `ENGINE_COMMIT` says `pending`, the stubs were generated from the engine checkout's working tree, for a proto change that has not been committed yet. Replace `pending` with the commit once it lands.

## License

Apache-2.0. See `LICENSE`.
