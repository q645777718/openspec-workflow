"""Tamper-evident decision evidence store.

Layout (under ``<change>/.decisions`` by default)::

    decisions/<decision-id>.json     one signed record per decision
    decisions.jsonl                  append-only hash-chained event log
    inbox/<decision-id>.request.json what the host adapter must present
    inbox/<decision-id>.response.json what the host bridge wrote back
    store.json                       store metadata / key id

The per-decision record is the state source for decisions.  It carries
``record_sha256`` over its own payload and, when a key is configured, an
HMAC-SHA256 signature.  The event log is a second, append-only witness.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import tempfile
from pathlib import Path

from .. import audit as AUDIT
from .model import DecisionRequest, canon, now_iso, sha256_canon


class StoreCorrupt(ValueError):
    pass


def _atomic_write(path: Path, payload: dict, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2, sort_keys=True)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


class DecisionStore:
    def __init__(self, root: Path | str, *, hmac_key: bytes | None = None,
                 require_signature: bool = False):
        self.root = Path(root)
        self.records_dir = self.root / "decisions"
        self.inbox_dir = self.root / "inbox"
        self.event_path = self.root / "decisions.jsonl"
        self.meta_path = self.root / "store.json"
        self.hmac_key = hmac_key
        self.require_signature = bool(require_signature)
        if not self.meta_path.exists():
            _atomic_write(self.meta_path, {
                "version": 1, "kind": "decision-store",
                "created_at": now_iso(),
                "key_id": self.key_id(),
                "signed": bool(hmac_key),
            })

    # ------------------------------------------------------------------ ids
    def key_id(self) -> str:
        if not self.hmac_key:
            return "none"
        return hashlib.sha256(self.hmac_key).hexdigest()[:16]

    def _request_path(self, decision_id: str) -> Path:
        safe = "".join(ch for ch in decision_id if ch.isalnum() or ch in "-_")
        return self.records_dir / f"{safe}.json"

    def inbox_path(self, decision_id: str, kind: str) -> Path:
        safe = "".join(ch for ch in decision_id if ch.isalnum() or ch in "-_")
        return self.inbox_dir / f"{safe}.{kind}.json"

    # -------------------------------------------------------------- signing
    def _sign(self, payload: dict) -> dict:
        if not self.hmac_key:
            return {}
        value = hmac.new(self.hmac_key, canon(payload).encode("utf-8"),
                         hashlib.sha256).hexdigest()
        return {"alg": "hmac-sha256", "key_id": self.key_id(), "value": value}

    def _verify_signature(self, request: DecisionRequest) -> list[str]:
        if not self.hmac_key:
            if self.require_signature:
                return ["store requires a signature but no key is configured"]
            return []
        if not request.signature:
            return ["missing signature"]
        if request.signature.get("key_id") != self.key_id():
            return ["signature key id mismatch"]
        want = self._sign(request.payload())
        if not hmac.compare_digest(str(request.signature.get("value", "")),
                                   str(want.get("value", ""))):
            return ["signature mismatch"]
        return []

    # ------------------------------------------------------------- persistence
    def save(self, request: DecisionRequest, *, event: str = "", actor: str = "controller") -> DecisionRequest:
        request.record_sha256 = sha256_canon(request.payload())
        request.signature = self._sign(request.payload())
        _atomic_write(self._request_path(request.decision_id), request.to_dict())
        if event:
            self.event(event, {
                "decision_id": request.decision_id,
                "status": request.status,
                "level": request.decision_level,
                "change_id": request.change_id,
                "phase": request.phase,
                "task_id": request.task_id,
                "decision_type": request.decision_type,
                "actor": actor,
                "record_sha256": request.record_sha256,
            })
        return request

    def load(self, decision_id: str) -> DecisionRequest | None:
        path = self._request_path(decision_id)
        if not path.is_file():
            return None
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise StoreCorrupt(f"unreadable decision {decision_id}: {exc}") from exc
        request = DecisionRequest.from_dict(raw)
        want = sha256_canon(request.payload())
        if request.record_sha256 != want:
            raise StoreCorrupt(f"decision {decision_id} hash mismatch (tampered)")
        problems = self._verify_signature(request)
        if problems:
            raise StoreCorrupt(f"decision {decision_id}: " + "; ".join(problems))
        return request

    def list(self) -> list[DecisionRequest]:
        if not self.records_dir.exists():
            return []
        out: list[DecisionRequest] = []
        for path in sorted(self.records_dir.glob("dec-*.json")):
            request = self.load(path.stem)
            if request is not None:
                out.append(request)
        return out

    def find(self, **filters) -> list[DecisionRequest]:
        out = []
        for request in self.list():
            if all(str(getattr(request, key, "")) == str(value)
                   for key, value in filters.items()):
                out.append(request)
        return out

    # ------------------------------------------------------------------ event
    def event(self, kind: str, data: dict) -> dict:
        log = AUDIT.AuditLog(self.event_path)
        record = log.append(kind, data)
        self._update_event_head()
        return record

    def _update_event_head(self) -> None:
        # Re-read the log while holding the anchor lock so concurrent appenders
        # converge on the real tail instead of writing a stale count.
        with AUDIT.file_lock(self.meta_path.with_suffix(self.meta_path.suffix + ".lock")):
            try:
                meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                meta = {}
            log = AUDIT.AuditLog(self.event_path)
            meta["event_count"] = len(log.records)
            meta["event_head"] = log.records[-1].get("hash", "") if log.records else ""
            meta["updated_at"] = now_iso()
            _atomic_write(self.meta_path, meta)

    def write_inbox(self, decision_id: str, kind: str, payload: dict) -> Path:
        path = self.inbox_path(decision_id, kind)
        _atomic_write(path, payload, mode=0o600)
        return path

    def read_inbox(self, decision_id: str, kind: str) -> dict | None:
        path = self.inbox_path(decision_id, kind)
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    # ----------------------------------------------------------------- verify
    def verify(self) -> tuple[bool, list[str]]:
        problems: list[str] = []
        # An initialised store with zero decisions is valid (a change may have
        # no human decisions yet). A missing store.json is not.
        if not self.records_dir.exists() and not self.meta_path.exists():
            problems.append("decision store metadata missing")
        for request in self.list():
            shape = request.validate()
            if shape:
                problems.append(f"{request.decision_id}: invalid shape: " + ", ".join(shape))
            if (request.decision_level == "L3" and not request.auto
                    and request.status not in ("CANCELLED", "INVALIDATED", "EXPIRED")):
                if not request.input_hash or not request.gate_hash:
                    problems.append(f"{request.decision_id}: L3 decision is not hash-bound")
            expected_challenge = (request.presentation or {}).get("challenge")
            for response in request.responses:
                recorded = str(response.get("challenge") or "")
                if expected_challenge and not recorded:
                    problems.append(
                        f"{request.decision_id}: response is missing challenge binding")
                elif expected_challenge and recorded != expected_challenge:
                    problems.append(
                        f"{request.decision_id}: response challenge mismatch")
        ok, audit_problems = AUDIT.AuditLog(self.event_path).verify()
        if not ok:
            problems.extend(f"event log: {p}" for p in audit_problems)
        # A hash chain alone cannot detect truncation (a prefix is still valid),
        # so the last-seen count/head is anchored in store.json.
        try:
            meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            meta = {}
        if meta.get("event_count") is not None:
            log = AUDIT.AuditLog(self.event_path)
            if len(log.records) != int(meta["event_count"]):
                problems.append(
                    f"event log truncated/replaced: {len(log.records)} != {meta['event_count']}")
            elif log.records and log.records[-1].get("hash") != meta.get("event_head"):
                problems.append("event log head mismatch (replaced)")
        return (not problems, problems)

    # --------------------------------------------------------------- summary
    def summary(self) -> dict:
        counts: dict[str, int] = {}
        for request in self.list():
            counts[request.status] = counts.get(request.status, 0) + 1
        return {"root": str(self.root), "total": sum(counts.values()),
                "by_status": counts, "key_id": self.key_id()}
