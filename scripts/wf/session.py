"""Expert session store for SESSION_RESUME.

A session belongs to exactly one (task, owner) pair. It is stored under the run
metadata directory with 0600 permissions and is never copied into candidates,
evidence, audit logs, or another expert's context. Resume is allowed only when
task identity, task version, input hash, gate hash, and owner all match.
"""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path

from .audit import sha256_text
from .errors import Rejected

MAX_MESSAGES = 40


def _atomic(path: Path, payload: dict, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".session-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def record_meta(record: dict) -> str:
    body = {k: v for k, v in record.items() if k != "record_sha256"}
    return sha256_text(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


class SessionStore:
    def __init__(self, run_dir: Path, max_messages: int = MAX_MESSAGES):
        self.dir = Path(run_dir) / "sessions"
        self.max_messages = max_messages

    def _path(self, task_id: str, owner: str) -> Path:
        safe_task = "".join(ch for ch in task_id if ch.isalnum() or ch in "-_")
        safe_owner = "".join(ch for ch in owner if ch.isalnum() or ch in "-_")
        return self.dir / f"{safe_task}--{safe_owner}.json"

    def save(self, *, task_id: str, owner: str, session_id: str, task_version: str,
             input_hash: str, gate_hash: str, messages: list, usage: dict | None = None) -> dict:
        if not isinstance(messages, list):
            raise Rejected("session messages must be a list")
        trimmed = messages[-self.max_messages:]
        record = {
            "version": 1,
            "task_id": task_id,
            "owner": owner,
            "session_id": session_id,
            "task_version": task_version,
            "input_hash": input_hash,
            "gate_hash": gate_hash,
            "messages": trimmed,
            "message_count": len(trimmed),
            "usage": usage or {},
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        record["record_sha256"] = record_meta(record)
        _atomic(self._path(task_id, owner), record)
        return record

    def load(self, task_id: str, owner: str) -> dict | None:
        path = self._path(task_id, owner)
        if not path.is_file():
            return None
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("record_sha256") != record_meta(record):
            raise Rejected(f"session record for {task_id}/{owner} is corrupt")
        return record

    def validate(self, record: dict | None, *, task_id: str, owner: str, task_version: str,
                 input_hash: str, gate_hash: str) -> tuple[bool, list[str]]:
        if not record:
            return False, ["no prior session"]
        checks = {
            "task_id": (record.get("task_id"), task_id),
            "owner": (record.get("owner"), owner),
            "task_version": (record.get("task_version"), task_version),
            "input_hash": (record.get("input_hash"), input_hash),
            "gate_hash": (record.get("gate_hash"), gate_hash),
        }
        reasons = [f"{key} mismatch" for key, (got, want) in checks.items() if got != want]
        if not record.get("session_id"):
            reasons.append("session_id missing")
        return (not reasons, reasons)

    def delete(self, task_id: str, owner: str) -> None:
        path = self._path(task_id, owner)
        if path.exists():
            path.unlink()
