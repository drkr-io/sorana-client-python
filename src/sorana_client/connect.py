"""gRPC channels to the Sorana daemon: the local Unix socket or mTLS."""

from __future__ import annotations

import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import grpc
import grpc.aio

# Client keepalive: the daemon allows client pings every 10 s or more and
# pings itself every 10 s, so 20 s keeps NAT and proxies warm without
# tripping its enforcement policy.
KEEPALIVE_OPTIONS: tuple[tuple[str, Any], ...] = (
    ("grpc.keepalive_time_ms", 20_000),
    ("grpc.keepalive_timeout_ms", 10_000),
    ("grpc.http2.max_pings_without_data", 0),
)


def default_socket_path() -> Path:
    """The daemon's default agent socket: ``$XDG_RUNTIME_DIR/sorana/agent.sock``
    on Linux and other Unix systems, ``~/.sorana/run/agent.sock`` on macOS."""
    if sys.platform == "darwin":
        return Path.home() / ".sorana" / "run" / "agent.sock"
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    if not runtime:
        raise RuntimeError("XDG_RUNTIME_DIR is not set; pass the socket path explicitly")
    return Path(runtime) / "sorana" / "agent.sock"


def unix_channel(
    path: str | os.PathLike[str] | None = None,
    *,
    options: Sequence[tuple[str, Any]] = (),
) -> grpc.aio.Channel:
    """Opens a channel over the daemon's Unix socket, by default
    ``default_socket_path()``. The daemon identifies the caller by its UID."""
    p = Path(path) if path is not None else default_socket_path()
    return grpc.aio.insecure_channel(f"unix:{p.absolute()}", options=[*KEEPALIVE_OPTIONS, *options])


def mtls_channel(
    address: str,
    *,
    ca_file: str | os.PathLike[str],
    cert_file: str | os.PathLike[str],
    key_file: str | os.PathLike[str],
    server_name: str | None = None,
    options: Sequence[tuple[str, Any]] = (),
) -> grpc.aio.Channel:
    """Opens a mutual-TLS channel to the daemon's remote listener at
    ``host:port``. The daemon only speaks TLS 1.3 and identifies the caller
    by the client certificate's URI SAN.

    ``ca_file`` verifies the daemon's certificate; ``cert_file`` and
    ``key_file`` are the client's PEM chain and key. ``server_name``
    overrides the name checked against the daemon's certificate when it
    differs from the host in ``address``.
    """
    creds = grpc.ssl_channel_credentials(
        root_certificates=Path(ca_file).read_bytes(),
        private_key=Path(key_file).read_bytes(),
        certificate_chain=Path(cert_file).read_bytes(),
    )
    opts = [*KEEPALIVE_OPTIONS, *options]
    if server_name:
        opts.append(("grpc.ssl_target_name_override", server_name))
    return grpc.aio.secure_channel(address, creds, options=opts)
