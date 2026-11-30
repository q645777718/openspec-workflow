"""Atomic application of a validated candidate to a working tree.

Candidates are deferred. Application re-checks the before-hash of every target
so a concurrent edit cannot be silently overwritten, writes through
temp+fsync+replace, and rolls back on any failure.
"""

from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path

from .errors import Rejected
from .policy import canonical, path_at, protected, write_allowed

MAX_FILE = 256 * 1024


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _atomic_write(path: Path, content: bytes, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".cand-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def apply_candidate(root: Path, candidate: dict, *, write_set: list[str] | None = None) -> dict:
    if candidate.get("status") != "CANDIDATE":
        raise Rejected("only CANDIDATE payloads may be applied")
    changes = candidate.get("changes")
    if not isinstance(changes, list) or not changes:
        raise Rejected("candidate has no changes")
    root = Path(root)
    planned = []
    for change in changes:
        path = canonical(change["path"])
        if protected(path):
            raise Rejected(f"protected path: {path}")
        if write_set is not None and not write_allowed(path, write_set):
            raise Rejected(f"path outside declared write_set: {path}")
        content = change.get("content")
        if not isinstance(content, str) or len(content.encode()) > MAX_FILE or "\0" in content:
            raise Rejected(f"invalid candidate content: {path}")
        target = path_at(root, path)
        current = target.read_bytes() if target.exists() else None
        before = change.get("beforeSha256")
        if before is None and current is not None:
            raise Rejected(f"drift: {path} exists but candidate expected a new file")
        if before is not None and (current is None or _sha(current) != before):
            raise Rejected(f"drift: {path} changed since the candidate was produced")
        planned.append((path, target, content.encode("utf-8"), current, change.get("afterSha256")))

    applied = []
    try:
        for path, target, payload, current, after in planned:
            mode = (target.stat().st_mode & 0o777) if target.exists() else 0o644
            _atomic_write(target, payload, mode)
            if after is not None and _sha(payload) != after:
                raise Rejected(f"candidate self-inconsistent for {path}")
            applied.append({"path": path, "sha256": _sha(payload),
                            "previous": None if current is None else _sha(current)})
    except Exception:
        # Roll back everything written so far.
        for path, target, _payload, current, _after in planned:
            if any(a["path"] == path for a in applied):
                try:
                    if current is None:
                        if target.exists():
                            target.unlink()
                    else:
                        _atomic_write(target, current, target.stat().st_mode & 0o777)
                except OSError:
                    pass
        raise
    return {"applied": applied, "root": str(root)}


def candidate_sha(candidate_path: Path) -> str:
    return _sha(Path(candidate_path).read_bytes())
