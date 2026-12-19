"""The CallControl client: Attach, Detach and UpdateKeys."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

import grpc.aio

from . import v1


class CallControl:
    """Brings calls into Sorana and manages their media keys. The caller's
    Principal needs the ``call-control`` scope. Calls are unary; gRPC errors
    surface as ``grpc.aio.AioRpcError``, for example FAILED_PRECONDITION
    when no Agent is connected or RESOURCE_EXHAUSTED at the Session cap."""

    def __init__(self, channel: grpc.aio.Channel) -> None:
        self._stub = v1.CallControlStub(channel)

    async def attach(
        self,
        join: v1.JoinDescriptor,
        metadata: Mapping[str, str] | None = None,
        *,
        timeout: float | None = None,
    ) -> str:
        """Attaches a call by its Join descriptor and returns the new
        Session's ID. ``metadata`` reaches the Agent opaquely."""
        resp = await self._stub.Attach(
            v1.AttachRequest(join_descriptor=join, metadata=dict(metadata or {})),
            timeout=timeout,
        )
        return resp.session_id

    async def detach(self, session_id: str, *, timeout: float | None = None) -> None:
        """Removes Sorana from the Session's call; the Session ends."""
        await self._stub.Detach(v1.DetachRequest(session_id=session_id), timeout=timeout)

    async def update_keys(
        self,
        session_id: str,
        keys: Iterable[v1.MediaKey],
        *,
        timeout: float | None = None,
    ) -> None:
        """Replaces the Session's media encryption keys with ``keys``."""
        await self._stub.UpdateKeys(
            v1.UpdateKeysRequest(session_id=session_id, keys=list(keys)),
            timeout=timeout,
        )


def fake_join(url: str = "fake://call") -> v1.JoinDescriptor:
    """A Join descriptor for the daemon's fake transport, for tests and
    demos: one unencrypted publish-and-subscribe ``fake://`` endpoint."""
    return v1.JoinDescriptor(
        endpoints=[
            v1.Endpoint(url=url, purpose=v1.ENDPOINT_PURPOSE_PUBLISH),
            v1.Endpoint(url=url, purpose=v1.ENDPOINT_PURPOSE_SUBSCRIBE),
        ],
        encryption_mode=v1.ENCRYPTION_MODE_NONE,
    )
