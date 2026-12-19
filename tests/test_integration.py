"""The echo scenario against a real daemon built from the engine checkout.

The daemon runs the fake transport and providers. Its fake ASR script makes
every fake:// Session speak two lines, so the echo agent has something to
echo. These tests build the daemon with Go; they are skipped without Go or
an engine checkout (../sorana, or $SORANA_ENGINE_DIR). $SORANA_BIN names a
prebuilt daemon instead.
"""

from __future__ import annotations

import asyncio
import contextlib
import datetime
import ipaddress
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
from collections.abc import AsyncIterator, Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

import sorana_client

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parent.parent
ENGINE = Path(os.environ.get("SORANA_ENGINE_DIR", ROOT.parent / "sorana"))
ECHO = ROOT / "examples" / "echo.py"
SCRIPT = ["hello there", "how are you"]


@pytest.fixture(scope="session")
def sorana_bin(tmp_path_factory: pytest.TempPathFactory) -> Path:
    if prebuilt := os.environ.get("SORANA_BIN"):
        return Path(prebuilt)
    if shutil.which("go") is None:
        pytest.skip("go is not installed")
    if not (ENGINE / "cmd" / "sorana").is_dir():
        pytest.skip(f"no engine checkout at {ENGINE}")
    out = tmp_path_factory.mktemp("bin") / "sorana"
    subprocess.run(
        ["go", "build", "-o", str(out), "./cmd/sorana"],
        cwd=ENGINE,
        env={**os.environ, "CGO_ENABLED": "0"},
        check=True,
    )
    return out


@pytest.fixture
def workdir() -> Iterator[Path]:
    # Short, so the socket path stays under the sun_path limit.
    with tempfile.TemporaryDirectory(prefix="sc-") as tmp:
        yield Path(tmp)


@contextlib.asynccontextmanager
async def daemon(sorana: Path, workdir: Path, extra: str = "", principal: str = "") -> AsyncIterator[Path]:
    """Runs the daemon on a socket in workdir; yields the socket path."""
    run = workdir / "run"
    run.mkdir(mode=0o700)
    sock = run / "agent.sock"
    principal = principal or f"unix_uid: {os.getuid()}"
    script = json.dumps(SCRIPT)
    config = workdir / "config.yaml"
    config.write_text(
        f"socket: {{path: {sock}}}\n"
        "sessions: {grace: 30s}\n"
        "agent: echo\n"
        "principals:\n"
        f"  - {{name: echo, {principal}, scopes: [agent, call-control]}}\n"
        "providers:\n"
        f"  asr: {{kind: fake, script: {script}}}\n"
        "  tts: {kind: fake, sample_rate: 48000}\n" + extra
    )
    log = (workdir / "daemon.log").open("wb")
    proc = await asyncio.create_subprocess_exec(
        str(sorana), "serve", "-config", str(config), stdout=log, stderr=subprocess.STDOUT
    )
    try:
        async with asyncio.timeout(10):
            while not sock.exists():
                assert proc.returncode is None, (workdir / "daemon.log").read_text()
                await asyncio.sleep(0.02)
        yield sock
    finally:
        if proc.returncode is None:
            proc.send_signal(signal.SIGTERM)
            try:
                async with asyncio.timeout(10):
                    await proc.wait()
            except TimeoutError:
                proc.kill()
                await proc.wait()
        log.close()


class Echo:
    """The echo example as a subprocess, with its JSON-line events."""

    def __init__(self, proc: asyncio.subprocess.Process) -> None:
        self.proc = proc
        self.events: list[dict[str, Any]] = []
        self._changed = asyncio.Condition()
        self._reader = asyncio.create_task(self._read())

    @classmethod
    async def start(cls, *args: str) -> Echo:
        proc = await asyncio.create_subprocess_exec(
            sys.executable,
            str(ECHO),
            # Slow enough that a reply is still streaming a few hundred ms
            # after its response.state pending, fast enough that the first
            # echo finishes before the user speaks again.
            "--word-delay",
            "0.1",
            *args,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        return cls(proc)

    async def _read(self) -> None:
        assert self.proc.stdout is not None
        async for line in self.proc.stdout:
            async with self._changed:
                self.events.append(json.loads(line))
                self._changed.notify_all()

    async def wait_for(self, ok: Callable[[dict[str, Any]], bool], timeout: float = 30) -> dict[str, Any]:
        try:
            async with asyncio.timeout(timeout), self._changed:
                while True:
                    for e in self.events:
                        if ok(e):
                            return e
                    if self._reader.done():
                        raise AssertionError(f"echo exited ({self.proc.returncode}); events: {self.events}")
                    await self._changed.wait()
        except TimeoutError:
            raise AssertionError(f"timed out; echo events: {self.events}") from None

    def kill(self) -> None:
        if self.proc.returncode is None:
            self.proc.kill()

    async def __aenter__(self) -> Echo:
        return self

    async def __aexit__(self, *exc: object) -> None:
        # Whatever happened, leave no agent running.
        self.kill()
        await self.proc.wait()
        await self._reader

    def messages(self, session: str) -> list[dict[str, Any]]:
        return [e for e in self.events if e["event"] == "message" and e["session"] == session]

    async def stop(self, sig: int = signal.SIGINT) -> int:
        if self.proc.returncode is None:
            self.proc.send_signal(sig)
        async with asyncio.timeout(10):
            code = await self.proc.wait()
            await self._reader
        return code


def state_is(response_id: str, state: str) -> Callable[[dict[str, Any]], bool]:
    def ok(e: dict[str, Any]) -> bool:
        p = e.get("payload", {})
        return (
            e.get("kind") == "response_state"
            and p.get("responseId") == response_id
            and p.get("state") == f"RESPONSE_STATE_KIND_{state}"
        )

    return ok


def committed(text: str) -> Callable[[dict[str, Any]], bool]:
    def ok(e: dict[str, Any]) -> bool:
        p = e.get("payload", {})
        return e.get("kind") == "turn_transcript" and p.get("committed") and p.get("text") == text

    return ok


async def test_echo_converses_and_resumes_across_restart(sorana_bin: Path, workdir: Path) -> None:
    state = workdir / "echo-state.json"
    async with daemon(sorana_bin, workdir) as sock:
        async with await Echo.start("--socket", str(sock), "--state", str(state), "--attach-fake") as first:
            sid = (await first.wait_for(lambda e: e["event"] == "attached"))["session"]

            # The agent converses: it echoes the first line and the engine
            # speaks the echo to the end.
            await first.wait_for(committed("hello there"))
            await first.wait_for(state_is("echo-t1", "COMPLETED"))

            # The second echo is still streaming word by word when the
            # agent dies without warning.
            await first.wait_for(committed("how are you"))
            await first.wait_for(state_is("echo-t2", "PENDING"))
            first.kill()
            assert await first.stop() == -signal.SIGKILL

        last = json.loads(state.read_text())["sessions"][sid]
        handled = {e["seq"] for e in first.messages(sid)}
        assert set(range(1, last + 1)) <= handled

        # A new process resumes from the stored seq: the engine replays
        # what the first one missed, starting right after it.
        async with await Echo.start("--socket", str(sock), "--state", str(state)) as second:
            resume = await second.wait_for(lambda e: e["event"] == "resume")
            assert resume == {"event": "resume", "session": sid, "last_seq": last}
            cancelled = await second.wait_for(state_is("echo-t2", "CANCELLED"))
            assert cancelled["payload"]["reason"] == "RESPONSE_END_REASON_AGENT_DISCONNECTED"
            # The Session goes on: the agent's welcome-back Response plays.
            await second.wait_for(state_is(f"back-{last}", "COMPLETED"))

            seqs = [e["seq"] for e in second.messages(sid)]
            assert seqs == list(range(last + 1, last + 1 + len(seqs))), "replay has a gap or a repeat"

            async with sorana_client.unix_channel(sock) as channel:
                await sorana_client.CallControl(channel).detach(sid, timeout=10)
            # Detach ends the Session with session.state ending, and the
            # agent forgets it.
            ending = await second.wait_for(lambda e: e.get("kind") == "session_state", timeout=10)
            assert ending["payload"] == {
                "state": "SESSION_STATE_KIND_ENDING",
                "reason": "SESSION_STATE_REASON_DETACHED",
            }
            await second.wait_for(lambda e: e["event"] == "end" and e["session"] == sid)
            assert await second.stop() == 0
        assert json.loads(state.read_text())["sessions"] == {}


async def test_echo_over_mtls(sorana_bin: Path, workdir: Path) -> None:
    certs = make_certs(workdir / "certs", agent_uri="spiffe://sorana.test/agent/echo")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    remote = (
        "remote:\n"
        f"  address: 127.0.0.1:{port}\n"
        "  tls:\n"
        f"    cert_file: {certs['server.crt']}\n"
        f"    key_file: {certs['server.key']}\n"
        f"    client_ca_file: {certs['ca.crt']}\n"
    )
    principal = "mtls_uri_san: 'spiffe://sorana.test/agent/echo'"
    async with (
        daemon(sorana_bin, workdir, extra=remote, principal=principal),
        await Echo.start(
            "--address",
            f"127.0.0.1:{port}",
            "--ca",
            str(certs["ca.crt"]),
            "--cert",
            str(certs["client.crt"]),
            "--key",
            str(certs["client.key"]),
            "--server-name",
            "sorana.test",
            "--attach-fake",
        ) as echo,
    ):
        await echo.wait_for(lambda e: e["event"] == "connected")
        await echo.wait_for(committed("hello there"))
        await echo.wait_for(state_is("echo-t1", "COMPLETED"))
        assert await echo.stop() == 0


def make_certs(directory: Path, agent_uri: str) -> dict[str, Path]:
    """A CA, a server certificate for sorana.test and 127.0.0.1, and a
    client certificate carrying agent_uri as its URI SAN."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

    directory.mkdir()
    now = datetime.datetime.now(datetime.UTC)
    out: dict[str, Path] = {}

    def write(name: str, data: bytes) -> None:
        out[name] = directory / name
        out[name].write_bytes(data)

    def key_pem(key: ec.EllipticCurvePrivateKey) -> bytes:
        return key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
        )

    def name(cn: str) -> x509.Name:
        return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])

    ca_key = ec.generate_private_key(ec.SECP256R1())
    ca = (
        x509.CertificateBuilder()
        .subject_name(name("sorana test CA"))
        .issuer_name(name("sorana test CA"))
        .public_key(ca_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(hours=1))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .sign(ca_key, hashes.SHA256())
    )
    write("ca.crt", ca.public_bytes(serialization.Encoding.PEM))

    def leaf(prefix: str, cn: str, san: list[x509.GeneralName], usage: x509.ObjectIdentifier) -> None:
        key = ec.generate_private_key(ec.SECP256R1())
        cert = (
            x509.CertificateBuilder()
            .subject_name(name(cn))
            .issuer_name(ca.subject)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(minutes=5))
            .not_valid_after(now + datetime.timedelta(hours=1))
            .add_extension(x509.SubjectAlternativeName(san), critical=False)
            .add_extension(x509.ExtendedKeyUsage([usage]), critical=False)
            .sign(ca_key, hashes.SHA256())
        )
        write(f"{prefix}.crt", cert.public_bytes(serialization.Encoding.PEM))
        write(f"{prefix}.key", key_pem(key))

    leaf(
        "server",
        "sorana.test",
        [x509.DNSName("sorana.test"), x509.IPAddress(ipaddress.ip_address("127.0.0.1"))],
        ExtendedKeyUsageOID.SERVER_AUTH,
    )
    leaf("client", "echo", [x509.UniformResourceIdentifier(agent_uri)], ExtendedKeyUsageOID.CLIENT_AUTH)
    return out
