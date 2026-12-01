"""Tamper-evident, redacted audit trail and evidence index.

The audit log lives in the run metadata directory (outside the business repo).
It is *not* a state source: the workpad remains authoritative. Its only job is
to make the execution trace verifiable and to prove that no credential or
sensitive source data was copied into evidence.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import tempfile
import time
from pathlib import Path

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None

REDACT_KEY = re.compile(r"(api[_-]?key|secret|token|passw|credential|authorization|cookie)", re.I)
SECRET_VALUE = re.compile(r"\b(sk-|Bearer\s+)[A-Za-z0-9._\-]{12,}")


def canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def redact(value):
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if REDACT_KEY.search(str(key)):
                out[key] = "<redacted>"
            else:
                out[key] = redact(item)
        return out
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        return SECRET_VALUE.sub("<redacted>", value)
    return value


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


@contextlib.contextmanager
def file_lock(path: Path):
    """Cross-process exclusive lock for shared run metadata.

    POSIX uses ``fcntl.flock``; Windows falls back to ``msvcrt.locking`` on one
    byte. A platform without either primitive gets a documented best-effort
    lock (no advisory exclusion), never an import-time failure.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+", encoding="utf-8") as fh:
        locked = False
        if fcntl is not None:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            locked = True
        elif os.name == "nt":  # pragma: no cover - Windows
            import msvcrt
            if fh.seek(0, os.SEEK_END) == 0:
                fh.write(" ")
                fh.flush()
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
            locked = True
        try:
            yield
        finally:
            if locked and fcntl is not None:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            elif locked:  # pragma: no cover - Windows
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)


class AuditLog:
    GENESIS = "0" * 64

    def __init__(self, path: Path):
        self.path = Path(path)
        self.records: list[dict] = []
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.records.append(json.loads(line))

    def _last_hash(self) -> str:
        return self.records[-1]["hash"] if self.records else self.GENESIS

    def append(self, kind: str, data: dict) -> dict:
        safe = redact(data)
        lock = self.path.with_suffix(self.path.suffix + ".lock")
        with file_lock(lock):
            records = []
            if self.path.exists():
                for line in self.path.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        records.append(json.loads(line))
            prev = records[-1]["hash"] if records else self.GENESIS
            record = {
                "seq": len(records),
                "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "kind": kind,
                "data": safe,
                "prev": prev,
            }
            record["hash"] = sha256_text(canonical({k: v for k, v in record.items() if k != "hash"}))
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as fh:
                fh.write(canonical(record) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
            self.records = records + [record]
            return record

    def verify(self) -> tuple[bool, list[str]]:
        problems = []
        prev = self.GENESIS
        for i, record in enumerate(self.records):
            if record.get("seq") != i:
                problems.append(f"record {i}: bad seq {record.get('seq')}")
            if record.get("prev") != prev:
                problems.append(f"record {i}: broken prev link")
            want = sha256_text(canonical({k: v for k, v in record.items() if k != "hash"}))
            if record.get("hash") != want:
                problems.append(f"record {i}: hash mismatch")
            prev = record.get("hash", "")
        return (not problems, problems)


class CostLedger:
    """Reservation accounting. Budgets are enforced at the controller boundary.

    Providers rarely expose a hard spend cap, so this ledger can only refuse or
    cancel at the call boundary; it never claims an absolute provider-side limit.
    """

    def __init__(self, path: Path, budget: dict | None = None):
        self.path = Path(path)
        self.budget = {
            "tokens": int((budget or {}).get("tokens", 1_000_000)),
            "cost": float((budget or {}).get("cost", 0.0)),
        }
        self.state = self._load()

    def _load(self) -> dict:
        if self.path.exists():
            state = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            state = {}
        state.setdefault("committed", {"tokens": 0, "cost": 0.0})
        state.setdefault("reserved", {})
        state.setdefault("entries", [])
        state.setdefault("committed_keys", [])
        state.setdefault("zero_calls", False)
        # Legacy ledgers predate committed_keys: rebuild from entries so the
        # idempotency guard also protects runs recorded by older versions.
        if not state["committed_keys"] and state["entries"]:
            state["committed_keys"] = [e.get("key") for e in state["entries"] if e.get("key")]
        return state

    def _save(self) -> None:
        _atomic_write(self.path, json.dumps(self.state, ensure_ascii=False, indent=2) + "\n")

    def _lock(self):
        return file_lock(self.path.with_suffix(self.path.suffix + ".lock"))

    def mark_zero_calls(self, reason: str = "no model calls") -> None:
        """A legitimate zero-call run still needs an explicit ledger, not silence."""
        with self._lock():
            self.state = self._load()
            self.state["zero_calls"] = True
            self.state["zero_calls_reason"] = reason
            self.state["entries"] = []
            self.state["committed_keys"] = []
            self.state["committed"] = {"tokens": 0, "cost": 0.0}
            self._save()

    def totals(self) -> dict:
        if self.path.exists():
            self.state = self._load()
        reserved_tokens = sum(r["tokens"] for r in self.state["reserved"].values())
        reserved_cost = sum(r["cost"] for r in self.state["reserved"].values())
        unpriced = sum(1 for e in self.state["entries"] if not e.get("priced", True))
        return {
            "committed_tokens": self.state["committed"]["tokens"],
            "committed_cost": round(self.state["committed"]["cost"], 6),
            "reserved_tokens": reserved_tokens,
            "reserved_cost": round(reserved_cost, 6),
            "budget_tokens": self.budget["tokens"],
            "budget_cost": self.budget["cost"],
            "remaining_tokens": self.budget["tokens"] - self.state["committed"]["tokens"] - reserved_tokens,
            "remaining_cost": round(self.budget["cost"] - self.state["committed"]["cost"] - reserved_cost, 6),
            "unpriced_entries": unpriced,
            "entries": len(self.state["entries"]),
            "zero_calls": bool(self.state.get("zero_calls")),
        }

    def reserve(self, key: str, tokens: int, cost: float = 0.0, *,
                priced: bool = True, cost_source: str = "") -> dict:
        with self._lock():
            self.state = self._load()
            if key in self.state["reserved"]:
                return self.state["reserved"][key]
            totals = self.totals()
            if tokens > totals["remaining_tokens"]:
                raise ValueError(f"token budget exhausted: need {tokens}, remaining {totals['remaining_tokens']}")
            if not priced and self.budget["cost"] > 0:
                raise ValueError("cost budget requires a price source or an explicit cost cap")
            if self.budget["cost"] > 0 and cost > totals["remaining_cost"]:
                raise ValueError(f"cost budget exhausted: need {cost}, remaining {totals['remaining_cost']}")
            self.state["reserved"][key] = {
                "tokens": int(tokens), "cost": float(cost), "at": time.time(),
                "priced": bool(priced), "cost_source": cost_source,
            }
            self._save()
            return self.state["reserved"][key]

    def commit(self, key: str, tokens: int, cost: float | None = None, usage: dict | None = None, *,
               priced: bool | None = None, cost_source: str | None = None,
               estimate: bool = False) -> dict:
        """Idempotent by key: repeated usage events or recovery replays count once."""
        with self._lock():
            self.state = self._load()
            for entry in self.state["entries"]:
                if entry.get("key") == key:
                    return entry
            reservation = self.state["reserved"].pop(key, {"tokens": 0, "cost": 0.0})
            if priced is None:
                priced = bool(reservation.get("priced", True))
            if cost_source is None:
                cost_source = str(reservation.get("cost_source", ""))
            cost_value = 0.0 if cost is None else float(cost)
            self.state["committed"]["tokens"] += int(tokens)
            self.state["committed"]["cost"] += cost_value
            entry = {
                "key": key, "reserved_tokens": reservation["tokens"], "actual_tokens": int(tokens),
                "cost": cost_value, "usage": redact(usage or {}), "at": time.time(),
                "priced": bool(priced), "cost_source": cost_source, "estimate": bool(estimate),
            }
            self.state["entries"].append(entry)
            if key not in self.state["committed_keys"]:
                self.state["committed_keys"].append(key)
            self._save()
            return entry

    def release(self, key: str) -> None:
        with self._lock():
            self.state = self._load()
            if self.state["reserved"].pop(key, None) is not None:
                self._save()

    def verify(self) -> tuple[bool, list[str]]:
        problems = []
        if self.path.exists():
            self.state = self._load()
        committed = sum(e["actual_tokens"] for e in self.state["entries"])
        if committed != self.state["committed"]["tokens"]:
            problems.append("committed tokens do not match entry sum")
        spent = sum(e["cost"] for e in self.state["entries"])
        if abs(spent - self.state["committed"]["cost"]) > 1e-9:
            problems.append("committed cost does not match entry sum")
        if self.budget["tokens"] > 0 and committed > self.budget["tokens"]:
            problems.append("committed tokens exceed budget")
        # The reverse sample that motivated this fix: budget 1, spent 2 must fail.
        if self.budget["cost"] > 0 and self.state["committed"]["cost"] > self.budget["cost"] + 1e-9:
            problems.append("committed cost exceed budget")
        if self.budget["cost"] > 0 and any(not e.get("priced", True) for e in self.state["entries"]):
            problems.append("cost budget set but some entries have no price source")
        keys = [e.get("key") for e in self.state["entries"]]
        if len(keys) != len(set(keys)):
            problems.append("duplicate committed ledger keys (non-idempotent commit)")
        return (not problems, problems)


class EvidenceIndex:
    """Maps change→run→phase→task→attempt→usage→diff→test→review→gate.

    Each entry stores the SHA-256 of the referenced artifact so the trace can be
    recomputed; a path alone is not evidence.
    """

    def __init__(self, path: Path):
        self.path = Path(path)
        self.entries: list[dict] = []
        if self.path.exists():
            self.entries = json.loads(self.path.read_text(encoding="utf-8"))

    def add(self, *, kind: str, link: dict, artifact: Path | None = None, digest: str = "") -> dict:
        if artifact is not None:
            raw = Path(artifact).read_bytes()
            digest = sha256_bytes(raw)
            link = {**link, "artifact": str(artifact), "bytes": len(raw)}
        entry = {"kind": kind, "link": redact(link), "sha256": digest, "at": time.time()}
        self.entries.append(entry)
        _atomic_write(self.path, json.dumps(self.entries, ensure_ascii=False, indent=2) + "\n")
        return entry

    def verify(self) -> tuple[bool, list[str]]:
        problems = []
        for i, entry in enumerate(self.entries):
            artifact = entry.get("link", {}).get("artifact")
            if artifact:
                path = Path(artifact)
                if not path.is_file():
                    problems.append(f"entry {i}: artifact missing: {artifact}")
                elif sha256_bytes(path.read_bytes()) != entry.get("sha256"):
                    problems.append(f"entry {i}: artifact hash mismatch: {artifact}")
        return (not problems, problems)
