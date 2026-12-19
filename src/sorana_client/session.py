"""Per-Session routing, handlers and Agent-to-engine requests."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import uuid
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from google.protobuf.message import Message

from . import v1
from .response import ResponseWriter

if TYPE_CHECKING:
    from .client import Client
    from .dial import Dial

log = logging.getLogger("sorana_client")

# Maps each AgentMessage payload type to its oneof field.
_PAYLOAD_FIELDS: dict[str, str] = {
    f.message_type.full_name: f.name for f in v1.AgentMessage.DESCRIPTOR.oneofs_by_name["payload"].fields
}

# session.error codes after which the Session is gone.
SESSION_GONE_CODES = frozenset({v1.SESSION_ERROR_CODE_SESSION_UNKNOWN, v1.SESSION_ERROR_CODE_RESUME_REJECTED})


def agent_message(session_id: str, payload: Message) -> v1.AgentMessage:
    """Wraps a payload such as ``v1.ResponseStart`` in its envelope."""
    field = _PAYLOAD_FIELDS.get(payload.DESCRIPTOR.full_name)
    if field is None:
        raise TypeError(f"{payload.DESCRIPTOR.full_name} is not an AgentMessage payload")
    m = v1.AgentMessage(session_id=session_id)
    getattr(m, field).CopyFrom(payload)
    return m


class SessionHandler:
    """Handles one Session's engine messages, in seq order.

    The client builds one handler per Session through the factory it was
    given, usually the subclass itself, and calls its hooks one message at
    a time; Sessions run concurrently with each other. A Session's seq is
    saved for resume only after its hook returns, so a slow hook delays
    only its own Session. An exception in a hook is logged and the Session
    goes on.

    ``on_message`` dispatches by payload to the typed hooks below and
    ignores payloads it does not know, as the protocol requires; override
    it to see every envelope.
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    async def on_message(self, msg: v1.EngineMessage) -> None:
        kind = msg.WhichOneof("payload")
        if kind is None:
            return
        hook = getattr(self, _HOOKS.get(kind, ""), None)
        if hook is not None:
            await hook(getattr(msg, kind))

    async def on_resume(self) -> None:
        """The Session is being resumed on a new connection. Replayed
        messages follow, then new ones; or a session.error if the engine
        could not resume it."""

    async def on_end(self) -> None:
        """The Session ended: it reported state ending, or a session-gone
        error. Terminal Response states may still follow."""

    async def on_started(self, m: v1.SessionStarted) -> None: ...
    async def on_state(self, m: v1.SessionState) -> None: ...
    async def on_participant_joined(self, m: v1.ParticipantJoined) -> None: ...
    async def on_participant_left(self, m: v1.ParticipantLeft) -> None: ...
    async def on_turn_started(self, m: v1.TurnStarted) -> None: ...
    async def on_transcript(self, m: v1.TurnTranscript) -> None: ...
    async def on_turn_reopened(self, m: v1.TurnReopened) -> None: ...
    async def on_response_state(self, m: v1.ResponseState) -> None: ...
    async def on_delivery_report(self, m: v1.DeliveryReport) -> None: ...
    async def on_reaction_result(self, m: v1.ReactionResult) -> None: ...
    async def on_acoustic_observation(self, m: v1.AcousticObservation) -> None: ...
    async def on_error(self, m: v1.SessionError) -> None: ...
    async def on_provider_error(self, m: v1.ProviderError) -> None: ...
    async def on_call_ring(self, m: v1.CallRing) -> None: ...
    async def on_usage_summary(self, m: v1.UsageSummary) -> None: ...
    async def on_media_key_rejected(self, m: v1.MediaKeyRejected) -> None: ...
    async def on_turn_draft(self, m: v1.TurnDraft) -> None: ...


_HOOKS = {
    "session_started": "on_started",
    "session_state": "on_state",
    "participant_joined": "on_participant_joined",
    "participant_left": "on_participant_left",
    "turn_started": "on_turn_started",
    "turn_transcript": "on_transcript",
    "turn_reopened": "on_turn_reopened",
    "response_state": "on_response_state",
    "delivery_report": "on_delivery_report",
    "reaction_result": "on_reaction_result",
    "acoustic_observation": "on_acoustic_observation",
    "session_error": "on_error",
    "provider_error": "on_provider_error",
    "call_ring": "on_call_ring",
    "usage_summary": "on_usage_summary",
    "media_key_rejected": "on_media_key_rejected",
    "turn_draft": "on_turn_draft",
}

# Queue markers: the Session is being resumed on a new connection; the
# client stops serving the Session once what is queued is handled.
_RESUME = object()
_STOP = object()


class Session:
    """One Session bound to this Agent, and the requests it can send.

    Sessions are created by the client when the engine first names them,
    or when it resumes them after a restart; never directly.
    """

    def __init__(
        self,
        client: Client,
        session_id: str,
        *,
        last_seq: int = 0,
        resumed: bool = False,
        dial: Dial | None = None,
    ) -> None:
        self._client = client
        self._id = session_id
        #: The call.dial that placed this Session, when this client dialled
        #: it; set before the handler is built.
        self.dial = dial
        self._resumed = resumed
        self._processed = last_seq
        self._enqueued = last_seq
        self._ended = False
        self._queue: asyncio.Queue[Any] = asyncio.Queue()
        self.handler: SessionHandler = client._handler_factory(self)
        self._task = asyncio.create_task(self._run(), name=f"sorana-session-{session_id}")

    @property
    def id(self) -> str:
        return self._id

    @property
    def resumed(self) -> bool:
        """True if this client took the Session over by resuming it
        rather than seeing its session.started."""
        return self._resumed

    @property
    def last_seq(self) -> int:
        """The seq of the last message the handler finished."""
        return self._processed

    @property
    def ended(self) -> bool:
        return self._ended

    # Routing, called by the client.

    def _deliver(self, msg: v1.EngineMessage) -> None:
        if msg.seq:
            # A replay after a reconnect repeats what is still queued.
            if msg.seq <= self._enqueued:
                return
            self._enqueued = msg.seq
        self._queue.put_nowait(msg)

    def _resume(self) -> None:
        # Resume asks from the last processed seq; whatever is still queued
        # comes again in the replay and is dropped by _deliver.
        self._resumed = True
        self._queue.put_nowait(_RESUME)

    def _finish(self) -> None:
        self._queue.put_nowait(_STOP)

    async def _close(self) -> None:
        self._task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await self._task

    async def _run(self) -> None:
        while True:
            item = await self._queue.get()
            if item is _STOP:
                return
            if item is _RESUME:
                await self._call(self.handler.on_resume())
                continue
            msg: v1.EngineMessage = item
            await self._call(self.handler.on_message(msg))
            if msg.seq:
                self._processed = msg.seq
                if not self._ended:
                    self._client._save(self._id, msg.seq)
            if not self._ended and _ends(msg):
                self._ended = True
                self._client._forget(self._id)
                await self._call(self.handler.on_end())

    async def _call(self, coro: Any) -> None:
        try:
            await coro
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("sorana session %s: handler failed", self._id)

    # Agent-to-engine requests.

    async def send(self, payload: Message) -> None:
        """Sends a payload such as ``v1.TurnHold()`` for this Session.

        Raises NotConnectedError while the client has no stream.
        """
        await self._client.send(agent_message(self._id, payload))

    def response(
        self,
        response_id: str | None = None,
        *,
        turn_id: str = "",
        priority: v1.ResponsePriority.ValueType = v1.RESPONSE_PRIORITY_UNSPECIFIED,
        ttl_ms: int = 0,
        filler: bool = False,
    ) -> ResponseWriter:
        """Returns a writer for a new Response; nothing is sent until it
        starts. Without ``response_id`` a random one is chosen. Use it as
        ``async with session.response(turn_id=t) as r: await r.write(...)``.
        """
        return ResponseWriter(
            self,
            response_id or f"r-{uuid.uuid4().hex}",
            turn_id=turn_id,
            priority=priority,
            ttl_ms=ttl_ms,
            filler=filler,
        )

    async def say(self, text: str, **kwargs: Any) -> str:
        """Speaks text as one complete Response and returns its ID. Takes
        the keyword arguments of ``response``."""
        async with self.response(**kwargs) as r:
            await r.write(text)
        return r.response_id

    async def accept(self, language: str = "") -> None:
        """call.accept: takes an incoming call, optionally setting its BCP 47
        language."""
        await self.send(v1.CallAccept(language=language))

    async def reject(self) -> None:
        """call.reject: declines an incoming call."""
        await self.send(v1.CallReject())

    async def hangup(self) -> None:
        """session.hangup: ends the call."""
        await self.send(v1.SessionHangup())

    async def set_language(self, language: str) -> None:
        """session.set_language: a BCP 47 tag such as "en-US" or "sk"."""
        await self.send(v1.SessionSetLanguage(language=language))

    async def hold(self) -> None:
        """turn.hold: no Turn commits until release or the configured cap."""
        await self.send(v1.TurnHold())

    async def release(self) -> None:
        """turn.release: ends a hold."""
        await self.send(v1.TurnRelease())

    async def pause(self, response_id: str = "") -> None:
        """playback.pause; an empty ID means the active Response."""
        await self.send(v1.PlaybackPause(response_id=response_id))

    async def resume_playback(self, response_id: str = "") -> None:
        """playback.resume; an empty ID means the active Response."""
        await self.send(v1.PlaybackResume(response_id=response_id))

    async def stop(self, response_id: str = "") -> None:
        """playback.stop; an empty ID means the active Response."""
        await self.send(v1.PlaybackStop(response_id=response_id))

    async def react(self, kind: str, *, intensity: float = 0.5, ttl_ms: int = 0, reaction_id: str | None = None) -> str:
        """reaction.request; returns the reaction_id that reaction.result
        will carry."""
        rid = reaction_id or f"x-{uuid.uuid4().hex}"
        await self.send(v1.ReactionRequest(reaction_id=rid, kind=kind, intensity=intensity, ttl_ms=ttl_ms))
        return rid

    async def reaction_policy(self, kinds: Iterable[str], *, intensity: float = 0.5) -> None:
        """reaction.policy: opts in to autonomous backchannels of these
        kinds, in order of preference; no kinds turns them off."""
        await self.send(v1.ReactionPolicy(backchannel_kinds=list(kinds), intensity=intensity))


def _ends(msg: v1.EngineMessage) -> bool:
    kind = msg.WhichOneof("payload")
    if kind == "session_state":
        return msg.session_state.state == v1.SESSION_STATE_KIND_ENDING
    if kind == "session_error":
        return msg.session_error.code in SESSION_GONE_CODES
    return False
