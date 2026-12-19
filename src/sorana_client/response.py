"""Streaming a Response's text with code-point offsets."""

from __future__ import annotations

import contextlib
from collections.abc import Iterable
from types import TracebackType
from typing import TYPE_CHECKING

from . import v1
from .errors import NotConnectedError

if TYPE_CHECKING:
    from .session import Session


class ResponseWriter:
    """Streams one Response: response.start, then response.delta messages
    at increasing code-point offsets, then response.done or
    response.cancel.

    Offsets count Unicode code points, which is what ``len`` counts on a
    Python ``str``, so the writer tracks them exactly for any text,
    including characters outside the Basic Multilingual Plane. The writer
    keeps the text it sent, so ``resend`` can repeat it from an offset:
    after a ``SESSION_ERROR_CODE_TEXT_LIMIT`` rejection, for example.
    Resending at an offset the engine already has is idempotent.

    As an async context manager it starts the Response on entry, and on
    exit sends response.done, or response.cancel if the block raised.
    """

    def __init__(
        self,
        session: Session,
        response_id: str,
        *,
        turn_id: str = "",
        priority: v1.ResponsePriority.ValueType = v1.RESPONSE_PRIORITY_UNSPECIFIED,
        ttl_ms: int = 0,
        filler: bool = False,
    ) -> None:
        self._session = session
        self._start = v1.ResponseStart(
            response_id=response_id,
            turn_id=turn_id,
            priority=priority,
            ttl_ms=ttl_ms,
            filler=filler,
        )
        self._chunks: list[str] = []
        self._offset = 0
        self._started = False
        self._finished = False

    @property
    def response_id(self) -> str:
        return self._start.response_id

    @property
    def offset(self) -> int:
        """Code points written so far: the offset of the next delta."""
        return self._offset

    @property
    def text(self) -> str:
        """The text written so far."""
        if len(self._chunks) > 1:
            self._chunks[:] = ["".join(self._chunks)]
        return self._chunks[0] if self._chunks else ""

    @property
    def finished(self) -> bool:
        """True once response.done or response.cancel was sent."""
        return self._finished

    async def start(self) -> None:
        """Sends response.start. Call it once, before any write."""
        if self._started:
            raise RuntimeError(f"response {self.response_id} already started")
        self._started = True
        await self._session.send(self._start)

    async def write(self, text: str, expressions: Iterable[v1.Expression] = ()) -> None:
        """Appends text as one response.delta at the current offset.

        Each Expression's ``offset`` is relative to the start of ``text``,
        from 0 to ``len(text)``; the writer turns it into the offset within
        the Response's full text. An empty text with no expressions sends
        nothing.
        """
        self._check_open()
        exprs = []
        for e in expressions:
            if not 0 <= e.offset <= len(text):
                raise ValueError(f"expression offset {e.offset} is outside the {len(text)} code points written")
            exprs.append(v1.Expression(kind=e.kind, value=e.value, offset=self._offset + e.offset))
        if not text and not exprs:
            return
        delta = v1.ResponseDelta(response_id=self.response_id, offset=self._offset, text=text, expressions=exprs)
        self._chunks.append(text)
        self._offset += len(text)
        await self._session.send(delta)

    async def resend(self, offset: int) -> None:
        """Sends the text written from ``offset`` on again, as one delta.

        Expressions are not resent: the engine takes them only with the
        delta that first delivers new text.
        """
        self._check_open()
        if not 0 <= offset <= self._offset:
            raise ValueError(f"offset {offset} is outside the {self._offset} code points written")
        if offset == self._offset:
            return
        await self._session.send(v1.ResponseDelta(response_id=self.response_id, offset=offset, text=self.text[offset:]))

    async def done(self) -> None:
        """Sends response.done: the Response's text is complete."""
        self._check_open()
        self._finished = True
        await self._session.send(v1.ResponseDone(response_id=self.response_id))

    async def cancel(self) -> None:
        """Sends response.cancel: the Response is withdrawn at any stage."""
        if self._finished or not self._started:
            self._finished = True
            return
        self._finished = True
        await self._session.send(v1.ResponseCancel(response_id=self.response_id))

    def _check_open(self) -> None:
        if not self._started:
            raise RuntimeError(f"response {self.response_id} not started")
        if self._finished:
            raise RuntimeError(f"response {self.response_id} already finished")

    async def __aenter__(self) -> ResponseWriter:
        await self.start()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._finished:
            return
        if exc_type is None:
            await self.done()
            return
        # Without a connection the engine has already cancelled it.
        with contextlib.suppress(NotConnectedError):
            await self.cancel()
