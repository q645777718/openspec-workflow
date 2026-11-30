"""Persistence, idempotency, failure classification, and bounded retry.

The run metadata directory holds checkpoints, leases, the cost ledger, and the
audit log. None of it is business state: recovery re-derives authority from the
workpad and gates, then uses checkpoints only to avoid repeating finished work.
"""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .errors import Rejected
from .audit import sha256_text


TRANSIENT = ("timeout", "worker failed", "unavailable", "temporar", "rate limit", "429", "502", "503", "504")
AUTH = ("auth", "401", "403", "unauthorized", "invalid api key", "permission")
BUDGET = ("budget", "exhausted", "limit exceeded")


def classify(text: str, exit_code: int | None = None) -> str:
    low = (text or "").lower()
    if any(k in low for k in AUTH):
        return "auth"
    if any(k in low for k in BUDGET):
        return "budget"
    if any(k in low for k in TRANSIENT):
        return "transient"
    if exit_code == 2:
        return "invalid"
    return "permanent"


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    retry_on: tuple[str, ...] = ("transient",)

    def should_retry(self, attempt: int, failure: str) -> bool:
        return attempt < self.max_attempts and failure in self.retry_on


class RunStore:
    """Atomic JSON store for checkpoints and the run manifest."""

    def __init__(self, directory: Path):
        self.dir = Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.checkpoints = self.dir / "checkpoints"
        self.checkpoints.mkdir(exist_ok=True)

    @staticmethod
    def _write(path: Path, payload: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=2, sort_keys=True)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    def read(self, name: str, default=None):
        path = self.dir / name
        if not path.exists():
            return default
        return json.loads(path.read_text(encoding="utf-8"))

    def write(self, name: str, payload: dict) -> Path:
        path = self.dir / name
        self._write(path, payload)
        return path

    def checkpoint_name(self, task_id: str) -> str:
        return f"{task_id}.json"

    def save_checkpoint(self, record: dict) -> Path:
        record = {**record, "checkpoint_sha256": sha256_text(json.dumps(
            {k: v for k, v in record.items() if k != "checkpoint_sha256"},
            sort_keys=True, separators=(",", ":")))}
        return self._write(self.checkpoints / self.checkpoint_name(record["task_id"]), record)

    def load_checkpoint(self, task_id: str) -> dict | None:
        path = self.checkpoints / self.checkpoint_name(task_id)
        if not path.exists():
            return None
        record = json.loads(path.read_text(encoding="utf-8"))
        want = sha256_text(json.dumps(
            {k: v for k, v in record.items() if k != "checkpoint_sha256"},
            sort_keys=True, separators=(",", ":")))
        if record.get("checkpoint_sha256") != want:
            raise Rejected(f"checkpoint for {task_id} is corrupt")
        return record


def idempotency_key(change: str, task_id: str, attempt: int, input_hash: str) -> str:
    return sha256_text(f"{change}|{task_id}|{attempt}|{input_hash}")[:32]


def reusable(checkpoint: dict | None, input_hash: str, candidate_sha: str | None = None) -> bool:
    """A checkpoint may be reused only when inputs are unchanged and nothing drifted."""
    if not checkpoint:
        return False
    if checkpoint.get("status") != "CANDIDATE":
        return False
    if checkpoint.get("input_hash") != input_hash:
        return False
    if candidate_sha and checkpoint.get("candidate_sha256") != candidate_sha:
        return False
    return True


FAILURE_GUIDANCE = {
    "auth": "检查模型凭据/权限；不得用其他凭据冒充，走 blocked。",
    "budget": "预算耗尽：提高预算或缩小范围；不得静默放行。",
    "transient": "有限次重试后仍失败则转 blocked 并保留真实退出码。",
    "invalid": "协议/身份/产物校验失败：按 return 等价处置，不得重派绕过。",
    "permanent": "确定性失败：修复后重跑，不得重试掩盖。",
}
