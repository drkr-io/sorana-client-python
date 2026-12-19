"""The Agent client: one multiplexed Connect stream, reconnecting with resume."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import uuid
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType, TracebackType
from typing import Any

import grpc
import grpc.aio

from . import v1
from ._version import __version__
from .dial import Dial
from .errors import NotConnectedError, ProtocolError, ReplacedError, SoranaError
from .session import SESSION_GONE_CODES, Session, SessionHandler
from .store import MemoryStore, SeqStore

log = logging.getLogger("sorana_client")

#: Protocol feature flags this client implements.
FEATURES: tuple[str, ...] = ("resume", "call.dial")

# Stream ends after which the client reconnects. ABORTED means a newer
# connection replaced this one; anything else not listed is a fault in the
# request or the credentials that a retry cannot fix.
_RETRYABLE = frozenset(
    {
        grpc.StatusCode.UNAVAILABLE,
        grpc.StatusCode.CANCELLED,
        grpc.StatusCode.UNKNOWN,
        grpc.StatusCode.INTERNAL,
        grpc.StatusCode.DEADLINE_EXCEEDED,
    }
)

HandlerFactory = Callable[[Session], SessionHandler]
EventHandler = Callable[[v1.EngineMessage], Awaitable[None]]
EngineHealthHandler = Callable[[v1.EngineHealth], Awaitable[None]]
ProviderHealthHandler = Callable[[v1.ProviderHealth], Awaitable[None]]


@dataclass(frozen=True)
class Backoff:
    """Delay between reconnect attempts: ``initial``, multiplied by
    ``multiplier`` after each failed attempt up to ``maximum``, and reset
    once a connection is acknowledged. Keep ``maximum`` well below the
    daemon's Grace window (default 30 s)."""

    initial: float = 0.1
    maximum: float = 2.0
    multiplier: float = 2.0


class Client:
    """Connects an Agent to Sorana over ``Agent.Connect``.

    The client sends Hello with its feature flags and the Sessions to
    resume, waits for HelloAck, then routes every engine message to its
    Session's handler, built per Session by ``handler``. Daemon-wide
    messages (empty session_id) go to ``on_event``, and engine.health and
    provider.health also to ``on_engine_health`` and
    ``on_provider_health``. ``dial`` places outbound calls.

    When the stream drops it reconnects and resumes every live Session
    from the last seq its handler processed; replayed messages it still
    holds are dropped, so each message reaches the handler once per
    process. With a FileStore the last seqs survive a restart too, and the
    new process resumes the stored Sessions.

    Use ``await client.run()`` until ``close()``, or ``async with`` to run
    it in the background.
    """

    def __init__(
        self,
        channel: grpc.aio.Channel,
        handler: HandlerFactory,
        *,
        store: SeqStore | None = None,
        on_event: EventHandler | None = None,
        on_engine_health: EngineHealthHandler | None = None,
        on_provider_health: ProviderHealthHandler | None = None,
        features: Sequence[str] = FEATURES,
        client_name: str = "sorana-client-python",
        client_version: str = __version__,
        backoff: Backoff = Backoff(),
        reconnect: bool = True,
    ) -> None:
        self._stub = v1.AgentStub(channel)
        self._handler_factory = handler
        self._store: SeqStore = store if store is not None else MemoryStore()
        self._on_event = on_event
        self._on_engine_health = on_engine_health
        self._on_provider_health = on_provider_health
        self._features = list(features)
        self._client_name = client_name
        self._client_version = client_version
        self._backoff = backoff
        self._reconnect = reconnect

        self._sessions: dict[str, Session] = {}
        self._stored: dict[str, int] | None = None
        self._call: grpc.aio.StreamStreamCall | None = None
        self._send_lock = asyncio.Lock()
        self._connected = asyncio.Event()
        self._hello_ack: v1.HelloAck | None = None
        self._acked = False
        self._closing = False
        self._events: asyncio.Queue[v1.EngineMessage] = asyncio.Queue()
        self._task: asyncio.Task[None] | None = None
        # Dials waiting for their call.dial_result, by idempotency_key, and
        # ringing ones, by session_id.
        self._dials: dict[str, Dial] = {}
        self._ringing: dict[str, Dial] = {}

    @property
    def hello_ack(self) -> v1.HelloAck | None:
        """The engine's HelloAck on the current or last connection."""
        return self._hello_ack

    @property
    def features(self) -> frozenset[str]:
        """Feature flags both sides announced on the last connection."""
        if self._hello_ack is None:
            return frozenset()
        return frozenset(self._features) & frozenset(self._hello_ack.features)

    @property
    def connected(self) -> bool:
        return self._connected.is_set()

    @property
    def sessions(self) -> Mapping[str, Session]:
        """Sessions this client knows, by ID, including ended ones until
        the next reconnect."""
        return MappingProxyType(self._sessions)

    async def wait_connected(self, timeout: float | None = None) -> None:
        """Waits until a connection is acknowledged."""
        async with asyncio.timeout(timeout):
            await self._connected.wait()

    async def send(self, msg: v1.AgentMessage) -> None:
        """Sends a raw envelope. Session.send is usually more convenient."""
        async with self._send_lock:
            call = self._call
            if call is None or not self._connected.is_set():
                raise NotConnectedError("not connected")
            try:
                await call.write(msg)
            except (grpc.aio.AioRpcError, asyncio.InvalidStateError) as e:
                raise NotConnectedError(str(e)) from e

    async def dial(
        self,
        *,
        matrix_user: str | None = None,
        matrix_room: str | None = None,
        language: str = "",
        idempotency_key: str | None = None,
        timeout: float | None = None,
    ) -> Dial:
        """Places an outbound call (call.dial) to a Matrix user, through the
        existing direct room, or to an allow-listed Matrix room, and returns
        once the engine answers with call.dial_result.

        Check ``Dial.outcome``: when ringing, ``await dial.wait()`` gives the
        Session once the callee answers, or the reason the ringing ended;
        ``dial.hangup()`` stops it. A dial with an ``idempotency_key`` the
        engine has seen in the last 10 minutes gets the first dial's result
        and places no call, so retry with the same key after a
        NotConnectedError. Needs the ``call.dial`` feature, which the engine
        announces only when Matrix is configured.
        """
        if (matrix_user is None) == (matrix_room is None):
            raise ValueError("pass exactly one of matrix_user and matrix_room")
        if self._acked and "call.dial" not in self.features:
            raise SoranaError("the engine does not offer call.dial")
        key = idempotency_key or f"dial-{uuid.uuid4().hex}"
        for ringing in self._ringing.values():
            if ringing.idempotency_key == key:
                return ringing
        d = self._dials.get(key)
        if d is None:
            d = Dial(self, key)
            self._dials[key] = d
            req = v1.CallDial(idempotency_key=key, language=language)
            if matrix_user is not None:
                req.matrix_user = matrix_user
            else:
                req.matrix_room = matrix_room or ""
            try:
                await self.send(v1.AgentMessage(call_dial=req))
            except BaseException:
                self._dials.pop(key, None)
                raise
        async with asyncio.timeout(timeout):
            await asyncio.shield(d._result)
        return d

    async def run(self) -> None:
        """Connects and serves until ``close()``. Reconnects on transient
        failures; raises ReplacedError when a newer connection of the same
        Principal takes over, and the gRPC error on a permanent failure
        such as a missing scope."""
        events = asyncio.create_task(self._events_loop(), name="sorana-events")
        delay = self._backoff.initial
        try:
            while not self._closing:
                try:
                    acked = await self._connect_once()
                except asyncio.CancelledError:
                    # close() cancels the call, which cancels its pending read.
                    task = asyncio.current_task()
                    if self._closing and task is not None and not task.cancelling():
                        return
                    raise
                except grpc.aio.AioRpcError as e:
                    if self._closing:
                        return
                    code = e.code()
                    if code == grpc.StatusCode.ABORTED:
                        raise ReplacedError(e.details() or "replaced by a newer connection") from e
                    if code not in _RETRYABLE or not self._reconnect:
                        raise
                    log.warning("sorana: stream ended (%s: %s); reconnecting", code.name, e.details())
                    acked = self._acked
                except asyncio.InvalidStateError:
                    # A write raced the end of the stream; its status
                    # arrives on the next attempt.
                    acked = self._acked
                if self._closing:
                    return
                if not self._reconnect:
                    raise NotConnectedError("stream ended")
                if acked:
                    delay = self._backoff.initial
                await asyncio.sleep(delay)
                delay = min(delay * self._backoff.multiplier, self._backoff.maximum)
        finally:
            events.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await events
            for s in list(self._sessions.values()):
                await s._close()

    async def close(self) -> None:
        """Ends the stream and stops serving. The daemon then keeps the
        Sessions for its Grace window, so a new client can resume them."""
        self._closing = True
        call = self._call
        if call is not None:
            call.cancel()
        if self._task is not None:
            with contextlib.suppress(asyncio.CancelledError, ReplacedError, grpc.aio.AioRpcError):
                await self._task

    async def __aenter__(self) -> Client:
        self._task = asyncio.create_task(self.run(), name="sorana-client")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        task = self._task
        self._closing = True
        if self._call is not None:
            self._call.cancel()
        if task is not None:
            self._task = None
            if exc_type is None:
                await task
            else:
                with contextlib.suppress(Exception, asyncio.CancelledError):
                    await task

    # Internals.

    async def _connect_once(self) -> bool:
        """Runs one connection; returns whether it was acknowledged."""
        self._acked = False
        resume = self._prepare_resume()
        call = self._stub.Connect(wait_for_ready=True)
        self._call = call
        try:
            hello = v1.Hello(
                features=self._features,
                client_name=self._client_name,
                client_version=self._client_version,
                resume=[v1.SessionResume(session_id=sid, last_seq=seq) for sid, seq in resume.items()],
            )
            await call.write(v1.AgentMessage(hello=hello))
            first = await call.read()
            if first is grpc.aio.EOF:
                return False
            if not first.HasField("hello_ack"):
                raise ProtocolError(f"first engine message is {first.WhichOneof('payload')}, want hello_ack")
            self._hello_ack = first.hello_ack
            self._acked = True
            for sid in resume:
                if sid in self._ringing and sid not in self._sessions:
                    continue  # not started yet: nothing to hand a handler
                self._session(sid, resumed=True)._resume()
            self._connected.set()
            log.info(
                "sorana: connected, engine %s, resuming %d session(s)", first.hello_ack.server_version, len(resume)
            )
            while True:
                msg = await call.read()
                if msg is grpc.aio.EOF:
                    return True
                self._route(msg)
        finally:
            self._connected.clear()
            self._call = None
            call.cancel()
            # A call.dial_result is not replayed: the caller retries with
            # the same idempotency_key.
            for d in self._dials.values():
                d._fail_result(NotConnectedError("connection lost before call.dial_result"))
            self._dials.clear()

    def _prepare_resume(self) -> dict[str, int]:
        """Returns the Sessions to resume, with their last processed seq,
        and stops serving ended ones."""
        for sid, s in list(self._sessions.items()):
            if s.ended:
                del self._sessions[sid]
                s._finish()
        if self._stored is None:
            self._stored = self._store.load()
        resume = dict(self._stored)
        resume.update({sid: s.last_seq for sid, s in self._sessions.items()})
        # Keep ringing calls: a Session the Hello does not name ends.
        for sid in self._ringing:
            resume.setdefault(sid, 0)
        if "resume" not in self._features:
            for sid in resume:
                self._forget(sid)
            return {}
        return resume

    def _session(self, sid: str, *, resumed: bool = False, dial: Dial | None = None) -> Session:
        s = self._sessions.get(sid)
        if s is None:
            last = (self._stored or {}).get(sid, 0)
            s = Session(self, sid, last_seq=last, resumed=resumed, dial=dial)
            self._sessions[sid] = s
        return s

    def _route(self, msg: v1.EngineMessage) -> None:
        kind = msg.WhichOneof("payload")
        if kind == "call_dial_result":
            self._dial_result(msg)
            return
        sid = msg.session_id
        if not sid:
            self._events.put_nowait(msg)
            return
        d = self._ringing.get(sid)
        if d is not None and self._dial_progress(d, msg, kind):
            return
        self._session(sid)._deliver(msg)

    def _dial_result(self, msg: v1.EngineMessage) -> None:
        r = msg.call_dial_result
        d = self._dials.pop(r.idempotency_key, None)
        if d is None:
            return  # a dial of an earlier connection; its caller has given up
        d._set_result(msg.session_id, r)
        if d.ringing:
            if msg.session_id in self._sessions:
                d._answered(self._sessions[msg.session_id])
            else:
                self._ringing[msg.session_id] = d

    def _dial_progress(self, d: Dial, msg: v1.EngineMessage, kind: str | None) -> bool:
        """Resolves a ringing dial from msg; returns whether msg was the
        ringing's own end, which no Session handler sees."""
        sid = msg.session_id
        if kind == "session_started":
            del self._ringing[sid]
            s = self._session(sid, dial=d)
            s._deliver(msg)
            d._answered(s)
            return True
        if sid in self._sessions or msg.seq:
            return False
        if kind == "session_state" and msg.session_state.state == v1.SESSION_STATE_KIND_ENDING:
            del self._ringing[sid]
            d._ended(msg.session_state.reason)
            return True
        if kind == "session_error" and msg.session_error.code in SESSION_GONE_CODES:
            del self._ringing[sid]
            d._lost(v1.SessionErrorCode.Name(msg.session_error.code))
            return True
        return False

    async def _events_loop(self) -> None:
        while True:
            msg = await self._events.get()
            kind = msg.WhichOneof("payload")
            if self._on_event is not None:
                await self._call_hook(self._on_event, msg)
            if kind == "engine_health" and self._on_engine_health is not None:
                await self._call_hook(self._on_engine_health, msg.engine_health)
            elif kind == "provider_health" and self._on_provider_health is not None:
                await self._call_hook(self._on_provider_health, msg.provider_health)

    @staticmethod
    async def _call_hook(hook: Callable[[Any], Awaitable[None]], arg: Any) -> None:
        try:
            await hook(arg)
        except Exception:
            log.exception("sorana: event handler failed")

    def _save(self, sid: str, seq: int) -> None:
        if self._stored is not None:
            self._stored[sid] = seq
        self._store.save(sid, seq)

    def _forget(self, sid: str) -> None:
        if self._stored is not None:
            self._stored.pop(sid, None)
        self._store.delete(sid)
