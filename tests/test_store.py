from __future__ import annotations

from pathlib import Path

from sorana_client import FileStore


def test_file_store_survives_reopen(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "seq.json"
    a = FileStore(path)
    assert a.load() == {}
    a.save("s1", 3)
    a.save("s2", 1)
    a.save("s1", 4)
    a.delete("s2")
    a.delete("missing")

    assert FileStore(path).load() == {"s1": 4}
    assert path.stat().st_mode & 0o777 == 0o600
    assert path.parent.stat().st_mode & 0o777 == 0o700
    # Only the file itself remains: no temporary files are left behind.
    assert [p.name for p in path.parent.iterdir()] == ["seq.json"]
