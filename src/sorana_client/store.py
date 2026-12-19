"""Persistence of each Session's last processed seq, for resume."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Protocol


class SeqStore(Protocol):
    """Keeps the last seq the Agent processed for each live Session.

    The client saves a seq only after the Session's handler returned for
    that message, so a restarted client resumes from what it actually
    processed. A message whose handler finished just before a crash may be
    delivered again: handling is at least once.
    """

    def load(self) -> dict[str, int]:
        """Returns every stored Session ID with its last processed seq."""
        ...

    def save(self, session_id: str, seq: int) -> None:
        """Records seq as the Session's last processed one."""
        ...

    def delete(self, session_id: str) -> None:
        """Forgets an ended Session."""
        ...


class MemoryStore:
    """A SeqStore that lives as long as the process: resume works across
    reconnects but not across client restarts."""

    def __init__(self) -> None:
        self._seqs: dict[str, int] = {}

    def load(self) -> dict[str, int]:
        return dict(self._seqs)

    def save(self, session_id: str, seq: int) -> None:
        self._seqs[session_id] = seq

    def delete(self, session_id: str) -> None:
        self._seqs.pop(session_id, None)


class FileStore:
    """A SeqStore in a JSON file, so resume survives a client restart.

    Every change rewrites the file atomically (write to a temporary file,
    then rename), so a crash leaves either the old or the new state. The
    file is created 0600 with its directory. Pass ``fsync=True`` to also
    survive a host crash, at the cost of one fsync per message.
    """

    def __init__(self, path: str | os.PathLike[str], *, fsync: bool = False) -> None:
        self._path = Path(path)
        self._fsync = fsync
        self._seqs: dict[str, int] | None = None

    @property
    def path(self) -> Path:
        return self._path

    def load(self) -> dict[str, int]:
        return dict(self._state())

    def save(self, session_id: str, seq: int) -> None:
        state = self._state()
        if state.get(session_id) == seq:
            return
        state[session_id] = seq
        self._write(state)

    def delete(self, session_id: str) -> None:
        state = self._state()
        if state.pop(session_id, None) is not None:
            self._write(state)

    def _state(self) -> dict[str, int]:
        if self._seqs is None:
            try:
                raw = json.loads(self._path.read_text())
            except FileNotFoundError:
                raw = {}
            sessions = raw.get("sessions", {})
            self._seqs = {str(k): int(v) for k, v in sessions.items()}
        return self._seqs

    def _write(self, state: dict[str, int]) -> None:
        self._path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self._path.parent, prefix=f".{self._path.name}.")
        try:
            with os.fdopen(fd, "w") as f:
                json.dump({"sessions": state}, f, sort_keys=True)
                if self._fsync:
                    f.flush()
                    os.fsync(f.fileno())
            os.replace(tmp, self._path)
        except BaseException:
            Path(tmp).unlink(missing_ok=True)
            raise
