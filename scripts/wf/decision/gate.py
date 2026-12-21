"""Decision Gate: fail closed when a required human decision is missing.

Wiring contract:
* ``workflow_ctl`` checks the gate before a phase/task/resume.
* ``workflow_run`` checks it before calling the model (so a direct worker call
  cannot bypass it) and when the worker asks for a decision.
* ``flow_gate`` checks it at phase/dispatch/task-done/done.

A change opts in by writing ``.flow/decision-gate.json`` (``decision_ctl init``).
When it is absent the gate is reported as ``unconfigured`` — never silently
treated as a pass for mandatory human decisions.
"""

from __future__ import annotations

import datetime
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from ..errors import ApprovalRequired
from ..audit import file_lock
from .probe import probe as probe_host
from .model import (APPROVED_STATUSES, UNRESOLVED_STATUSES,
                    DecisionRequest, now_iso)
from .policy import DecisionPolicy
from .store import DecisionStore

CONFIG_REL = Path(".flow") / "decision-gate.json"
STORE_REL = Path(".decisions")


def load_config(change_dir: Path | str) -> dict | None:
    path = Path(change_dir) / CONFIG_REL
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def write_config(change_dir: Path | str, *, enabled: bool = True,
                 phase_requirements_mode: str = "declared",
                 applicable_types: dict | None = None, host: str | None = None,
                 extra: dict | None = None) -> dict:
    change = Path(change_dir)
    path = change / CONFIG_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    probe = probe_host(host)
    payload = {
        "version": 1,
        "kind": "decision-gate",
        "enabled": bool(enabled),
        "phase_requirements_mode": ("all" if phase_requirements_mode == "all" else "declared"),
        "applicable_types": applicable_types or {},
        "host": host or probe.host,
        "capability": probe.level,
        "created_at": now_iso(),
        **(extra or {}),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    return payload


def store_root(change_dir: Path | str, config: dict | None = None) -> Path:
    change = Path(change_dir)
    if config and config.get("store"):
        root = Path(str(config["store"]))
        return root if root.is_absolute() else change / root
    return change / STORE_REL


def open_store(change_dir: Path | str, config: dict | None = None) -> DecisionStore:
    key = None
    key_file = os.environ.get("OPENSPEC_DECISION_HMAC_KEY_FILE")
    if key_file and Path(key_file).is_file():
        key = Path(key_file).read_bytes()
    require = bool((config or {}).get("require_signature"))
    return DecisionStore(store_root(change_dir, config), hmac_key=key,
                         require_signature=require)


def open_policy(config: dict | None = None) -> DecisionPolicy:
    matrix = (config or {}).get("matrix")
    return DecisionPolicy(matrix) if matrix else DecisionPolicy()


@dataclass
class Verdict:
    ok: bool
    mode: str
    approved: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    pending: list[dict] = field(default_factory=list)
    invalid: list[dict] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    degraded: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "ok": self.ok,
            "mode": self.mode,
            "approved": list(self.approved),
            "missing": list(self.missing),
            "pending": list(self.pending),
            "invalid": list(self.invalid),
            "notes": list(self.notes),
            "degraded": list(self.degraded),
        }

    def brief(self) -> dict:
        return {
            "what_is_missing": (
                [f"缺决策：{m}" for m in self.missing]
                + [f"待决策：{p.get('decision_id')} {p.get('title')}" for p in self.pending]
                + [f"无效决策：{i.get('decision_id')} {i.get('reason')}" for i in self.invalid]
            ),
            "why_it_blocks_acceptance": (
                "这些是 L2/L3 人工决策；没有真实用户授权，任务不能继续，"
                "门禁也不得判 pass。"
            ),
            "what_human_must_do": (
                "按 pending 列表完成宿主交互，或运行 "
                "python3 scripts/decision_ctl.py status / respond。"
            ),
            "mode": self.mode,
        }


def _parse_iso(value: str | None) -> datetime.datetime | None:
    if not value:
        return None
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def latest_scope_decision(store) -> str:
    """Last approved requirement_scope decision in the append-only event log.

    Append order is the authority (timestamps have second granularity). Returns
    an empty string when the log is unavailable/empty.
    """
    from .. import audit as _AUDIT
    try:
        records = _AUDIT.AuditLog(store.event_path).records
    except Exception:  # noqa: BLE001
        return ""
    latest = ""
    for record in records:
        data = record.get("data") or {}
        if data.get("decision_type") != "requirement_scope":
            continue
        if data.get("status") not in ("APPROVED", "APPLIED"):
            continue
        latest = str(data.get("decision_id") or "")
    return latest


class DecisionGate:
    def __init__(self, change_dir: Path | str, *, config: dict | None = None,
                 store: DecisionStore | None = None, policy: DecisionPolicy | None = None):
        self.change_dir = Path(change_dir)
        self.config = config if config is not None else load_config(change_dir)
        self.store = store or open_store(change_dir, self.config)
        self.policy = policy or open_policy(self.config)
        self.change_id = self.change_dir.name

    @property
    def mode(self) -> str:
        if not self.config or not self.config.get("enabled", True):
            return "unconfigured"
        return "enforced"

    # -------------------------------------------------------------- validity
    def _approval_problem(self, record: DecisionRequest, *, input_hash: str,
                          gate_hash: str) -> str:
        if record.status not in APPROVED_STATUSES:
            return f"status={record.status}"
        target = record
        if record.merged_into:
            target = self.store.load(record.merged_into) or record
            if target.status not in APPROVED_STATUSES:
                return f"merged parent {target.decision_id} is {target.status}"
        if self.policy.hash_binding_required(target.decision_level):
            if not target.input_hash or not target.gate_hash:
                return "L3 decision is not hash-bound"
        if input_hash and target.input_hash and target.input_hash != input_hash:
            return "input hash drifted"
        if gate_hash and target.gate_hash and target.gate_hash != gate_hash:
            return "gate hash drifted"
        response = target.latest_response()
        if not response:
            return "approved without a response record"
        trust = response.get("trust") or response.get("source") or "none"
        if not self.policy.trust_ok(target.decision_level, trust,
                                    identity_verified=bool(response.get("identity_verified"))):
            return f"trust={trust} is insufficient for {target.decision_level}"
        if self.policy.adapter_match_required(target.decision_level):
            attested = (response.get("attestation") or {}).get("adapter")
            if attested and attested != target.adapter:
                return f"adapter mismatch ({attested} != {target.adapter})"
        expires = _parse_iso(target.expires_at)
        if expires and datetime.datetime.now(datetime.timezone.utc) > expires:
            return "approval expired"
        return ""

    # ------------------------------------------------------- requirements ledger
    def _requirements_path(self) -> Path:
        return self.store.root / "requirements.json"

    def _load_requirements(self) -> dict:
        path = self._requirements_path()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            return raw if isinstance(raw, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _record_requirements(self, phase, task_id, types: list[str]) -> None:
        """Remember required types so deleting decision_types cannot bypass them."""
        if phase is None:
            return
        key = f"{phase}:{task_id or '*'}"
        path = self._requirements_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with file_lock(path.with_suffix(path.suffix + ".lock")):
            data = self._load_requirements()
            merged = sorted(set(data.get(key, [])) | set(types))
            if data.get(key) != merged:
                data[key] = merged
                tmp = path.with_suffix(path.suffix + ".tmp")
                tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2,
                                          sort_keys=True) + "\n", encoding="utf-8")
                os.replace(tmp, path)

    # -------------------------------------------------------------- evaluate
    def evaluate(self, *, phase: str | int | None = None, task_id: str | None = None,
                 decision_types: list[str] | None = None,
                 input_hash: str = "", gate_hash: str = "",
                 context: dict | None = None,
                 require_all_phase: bool = False) -> Verdict:
        mode = self.mode
        cfg = self.config or {}
        required: list[str] = list(decision_types or [])
        if phase is not None:
            applicable = cfg.get("applicable_types") or {}
            extra = applicable.get(str(phase)) or []
            for name in extra:
                if name not in required:
                    required.append(name)
        if phase is not None and (require_all_phase
                                  or cfg.get("phase_requirements_mode") == "all"):
            for name in self.policy.phase_requirements_for(phase):
                if name not in required:
                    required.append(name)
        if phase is not None:
            for name in self._load_requirements().get(f"{phase}:{task_id or '*'}", []):
                if name not in required:
                    required.append(name)
            self._record_requirements(phase, task_id, required)
        verdict = Verdict(ok=True, mode=mode)

        records = self.store.find(change_id=self.change_id)
        scoped = [r for r in records
                  if (phase is None or str(r.phase) == str(phase))
                  and (task_id is None or r.task_id in ("", task_id))]
        # Cross-phase blockers: unresolved clarifications that opt into
        # blocks_phases containing the current phase (normal /sdd path).
        cross_blockers = []
        if phase is not None:
            phase_s = str(phase)
            for r in records:
                if r.status not in UNRESOLVED_STATUSES:
                    continue
                blocks = [str(x) for x in (getattr(r, "blocks_phases", None) or [])]
                if phase_s not in blocks:
                    continue
                if task_id is not None and r.task_id not in ("", task_id):
                    affected = list(getattr(r, "affected_tasks", None) or [])
                    if task_id not in affected:
                        continue
                if r.decision_id not in {x.decision_id for x in scoped}:
                    cross_blockers.append(r)

        # 1) Required types must have a valid approval.
        for decision_type in required:
            matches = [r for r in scoped if r.decision_type == decision_type]
            approved = [r for r in matches if r.status in APPROVED_STATUSES]
            unresolved = [r for r in matches if r.status in UNRESOLVED_STATUSES]
            revoked = [r for r in matches
                       if r.status in {"INVALIDATED", "EXPIRED", "CANCELLED"}]
            valid = []
            for record in approved:
                problem = self._approval_problem(record, input_hash=input_hash,
                                                 gate_hash=gate_hash)
                if problem:
                    verdict.invalid.append({"decision_id": record.decision_id,
                                            "decision_type": record.decision_type,
                                            "reason": problem})
                else:
                    valid.append(record)
            if valid:
                verdict.approved.extend(r.decision_id for r in valid)
            elif unresolved:
                verdict.pending.extend(_pending_row(r) for r in unresolved)
                verdict.ok = False
            elif revoked:
                for record in revoked:
                    verdict.invalid.append({
                        "decision_id": record.decision_id,
                        "decision_type": record.decision_type,
                        "reason": f"status={record.status}",
                    })
                verdict.ok = False
            elif any(i["decision_type"] == decision_type for i in verdict.invalid):
                verdict.ok = False
            else:
                verdict.missing.append(decision_type)
                verdict.ok = False

        # 2) Any unresolved decision in scope blocks even if not in the required set.
        for record in scoped:
            if record.status in UNRESOLVED_STATUSES:
                row = _pending_row(record)
                if not any(p["decision_id"] == row["decision_id"] for p in verdict.pending):
                    verdict.pending.append(row)
                verdict.ok = False

        # 3) Cross-phase blocks_phases (opt-in; does not freeze unrelated Phase 0 Qs).
        for record in cross_blockers:
            row = _pending_row(record)
            if not any(p["decision_id"] == row["decision_id"] for p in verdict.pending):
                verdict.pending.append(row)
            verdict.ok = False

        if mode == "unconfigured":
            # 注意：evaluate 是**纯查询**，unconfigured 时 required 可能为空（ok=True）。
            # fail-closed 由执法点负责（osw_state.require_decisions_ok /
            # verify.py check_decisions）——它们把 unconfigured 当缺失处理。
            verdict.notes.append(
                "decision gate is unconfigured for this change; enforcement points "
                "treat phase requirements as missing. Run decision_ctl init.")
        if verdict.pending:
            verdict.notes.append(f"{len(verdict.pending)} decision(s) awaiting a real human response")
        if verdict.missing:
            verdict.notes.append("missing mandatory decision types: " + ", ".join(verdict.missing))
        return verdict

    def require_clear(self, **kwargs) -> Verdict:
        verdict = self.evaluate(**kwargs)
        if not verdict.ok:
            raise ApprovalRequired(json.dumps(verdict.brief(), ensure_ascii=False))
        return verdict

    # ---------------------------------------------------------------- summary
    def summary(self) -> dict:
        store_summary = self.store.summary()
        return {"change_id": self.change_id, "mode": self.mode,
                "config": self.config, "store": store_summary}


def _pending_row(record: DecisionRequest) -> dict:
    return {
        "decision_id": record.decision_id,
        "decision_type": record.decision_type,
        "level": record.decision_level,
        "title": record.title,
        "status": record.status,
        "phase": record.phase,
        "task_id": record.task_id,
        "blocks_phases": [str(x) for x in (
            getattr(record, "blocks_phases", None) or [])],
        "adapter": record.adapter,
        "expires_at": record.expires_at,
    }


def check(change_dir: Path | str, **kwargs) -> dict:
    return DecisionGate(change_dir).evaluate(**kwargs).to_dict()
