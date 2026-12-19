"""Outbound calls placed with call.dial."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from . import v1
from .errors import SoranaError
from .session import agent_message

if TYPE_CHECKING:
    from .client import Client
    from .session import Session


class DialLostError(SoranaError):
    """The engine no longer knows a ringing call, for example because its
    resume after a reconnect was rejected."""


class Dial:
    """One call.dial: its call.dial_result, then, while it rings, the
    outcome of the ringing.

    ``result`` is set by the time ``Client.dial`` returns. When its outcome
    is ``CALL_DIAL_OUTCOME_RINGING``, ``session_id`` names the Session
    being rung, ``wait()`` resolves once the callee answers or the ringing
    ends, and ``hangup()`` stops the ringing.
    """

    def __init__(self, client: Client, idempotency_key: str) -> None:
        self._client = client
        self.idempotency_key = idempotency_key
        self.session_id = ""
        loop = asyncio.get_running_loop()
        self._result: asyncio.Future[v1.CallDialResult] = loop.create_future()
        self._answer: asyncio.Future[Session | v1.SessionStateReason.ValueType] = loop.create_future()

    @property
    def result(self) -> v1.CallDialResult:
        """The engine's call.dial_result."""
        return self._result.result()

    @property
    def outcome(self) -> v1.CallDialOutcome.ValueType:
        return self.result.outcome

    @property
    def ringing(self) -> bool:
        """True when the callee was rung, whatever happened since."""
        return self.outcome == v1.CALL_DIAL_OUTCOME_RINGING

    @property
    def done(self) -> bool:
        """True once the callee answered or the ringing ended."""
        return self._answer.done()

    async def wait(self, timeout: float | None = None) -> Session | v1.SessionStateReason.ValueType:
        """Waits for the ringing to end. Returns the Session when the callee
        answered (its handler gets session.started as usual), or the
        ``SessionStateReason`` it ended with: ``RING_TIMEOUT``,
        ``CALL_DECLINED``, ``AGENT_HANGUP``, ``CALL_ENDED`` or
        ``MEMBERSHIP_EXPIRED``. Raises DialLostError if the engine lost
        the call, and RuntimeError if the dial did not ring at all."""
        if not self.ringing:
            name = v1.CallDialOutcome.Name(self.outcome)
            raise RuntimeError(f"dial {self.idempotency_key} did not ring: {name}")
        async with asyncio.timeout(timeout):
            return await asyncio.shield(self._answer)

    async def hangup(self) -> None:
        """Stops ringing the callee, or ends the call if they answered. The
        engine ends the Session with reason ``AGENT_HANGUP``."""
        if not self.ringing:
            return
        await self._client.send(agent_message(self.session_id, v1.SessionHangup()))

    # Resolution, called by the client.

    def _set_result(self, session_id: str, result: v1.CallDialResult) -> None:
        if result.outcome == v1.CALL_DIAL_OUTCOME_RINGING:
            self.session_id = session_id
        if not self._result.done():
            self._result.set_result(result)

    def _fail_result(self, err: BaseException) -> None:
        if not self._result.done():
            self._result.set_exception(err)
            # Mark it retrieved: the caller may have stopped waiting.
            self._result.exception()

    def _answered(self, session: Session) -> None:
        if not self._answer.done():
            self._answer.set_result(session)

    def _ended(self, reason: v1.SessionStateReason.ValueType) -> None:
        if not self._answer.done():
            self._answer.set_result(reason)

    def _lost(self, message: str) -> None:
        if not self._answer.done():
            self._answer.set_exception(DialLostError(message))
            self._answer.exception()
