"""Errors raised by the client."""

from __future__ import annotations


class SoranaError(Exception):
    """Base class of the client's errors."""


class NotConnectedError(SoranaError):
    """A message could not be sent because no Connect stream is up.

    The engine cancels a Response whose text was not done when the
    connection drops, so there is nothing to retry: resume, then act on
    the replayed messages.
    """


class ReplacedError(SoranaError):
    """A newer connection of the same Principal replaced this one. The
    client stops rather than fight over the Principal's Sessions."""


class ProtocolError(SoranaError):
    """The engine answered outside the protocol, for example without a
    HelloAck."""
