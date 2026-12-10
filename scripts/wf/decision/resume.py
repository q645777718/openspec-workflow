"""Workflow resume for pending decisions, including safe host switches.

Rules:
* A pending decision is never auto-approved on resume.
* Switching to a higher-capability host must not elevate an old *pending*
  request into an approval; it is re-presented and still needs a response.
* Switching to H0 blocks: there is no human channel.
* Approved decisions keep their evidence; a host switch does not revoke them,
  but their attestation adapter is still checked by the gate.
"""

from __future__ import annotations

from pathlib import Path

from .probe import probe as probe_host
from .gate import DecisionGate, load_config
from .model import CAPABILITY_ORDER, UNRESOLVED_STATUSES, DecisionStatus
from .spi import default_registry


class ResumePlanner:
    def __init__(self, change_dir: Path | str, *, current_host: str | None = None,
                 gate: DecisionGate | None = None):
        self.change_dir = Path(change_dir)
        self.config = load_config(change_dir)
        self.gate = gate or DecisionGate(change_dir, config=self.config)
        self.registry = default_registry()
        self.current_host = current_host or probe_host().host

    def _adapter(self, host: str):
        return self.registry.route(host)

    def plan(self) -> dict:
        current = probe_host(self.current_host)
        pending = [r for r in self.gate.store.find(change_id=self.change_dir.name)
                   if r.status in UNRESOLVED_STATUSES]
        rows = []
        blocked = []
        resume_questions = []
        for record in pending:
            row = {
                "decision_id": record.decision_id,
                "decision_type": record.decision_type,
                "level": record.decision_level,
                "status": record.status,
                "presented_host": record.host,
                "presented_adapter": record.adapter,
                "task_id": record.task_id,
                "question": record.question,
            }
            saved = (record.presentation or {}).get("saved_for_approval")
            if saved:
                row["saved_for_approval"] = True
                resume_questions.append({
                    "decision_id": record.decision_id,
                    "question": record.question,
                    "decision_type": record.decision_type,
                })
            if current.level == "H0":
                row["action"] = "BLOCK"
                row["reason"] = "current host has no reliable human channel (H0)"
                blocked.append(row)
            elif record.host and record.host != current.host:
                action = "REPRESENT" if record.status in {
                    DecisionStatus.PENDING.value, DecisionStatus.PRESENTED.value} else "REVIEW"
                row["action"] = action
                row["reason"] = f"host switched {record.host} -> {current.host}"
                row["target_capability"] = current.level
            elif saved:
                row["action"] = "RESUME_SAME_QUESTION"
                row["reason"] = "restore the same clarification after approval"
            else:
                row["action"] = "AWAIT"
                row["reason"] = "same host; waiting for the existing response"
            rows.append(row)
        return {
            "change_id": self.change_dir.name,
            "current_host": current.host,
            "current_capability": current.level,
            "pending": rows,
            "blocked": blocked,
            "resume_questions": resume_questions,
            "can_resume": not blocked,
            "note": ("pending decisions are never auto-approved; resume only "
                     "re-presents or waits for a real response; "
                     "duplicate restore must not re-register the same question"),
        }

    def restore(self, host: str | None = None) -> dict:
        """Re-present unresolved decisions through the current host adapter.

        Idempotent for the same pending clarification: repeated restore does not
        create a second DecisionStore record (fingerprint dedupe at submit time;
        here we only re-present existing ids).
        """
        host = host or self.current_host
        adapter = self._adapter(host)
        capability = adapter.probe()
        done = []
        same_questions = []
        if capability.level == "H0":
            return {"status": "BLOCKED",
                    "reason": "current host has no reliable human channel (H0)",
                    "restored": done, "same_questions": same_questions}
        for record in self.gate.store.find(change_id=self.change_dir.name):
            if record.status not in {DecisionStatus.PENDING.value,
                                     DecisionStatus.PRESENTED.value,
                                     DecisionStatus.COMMENTED.value}:
                continue
            record.host = host
            record.adapter = adapter.host_id
            prior_restores = int((record.presentation or {}).get("restore_count") or 0)
            record.presentation = {
                **(record.presentation or {}),
                "rehosted_to": host,
                "capability": capability.level,
                "restore_count": prior_restores + 1,
            }
            if (record.presentation or {}).get("saved_for_approval"):
                same_questions.append({
                    "decision_id": record.decision_id,
                    "question": record.question,
                    "restore_count": prior_restores + 1,
                })
            if record.status in {DecisionStatus.PENDING.value,
                                 DecisionStatus.COMMENTED.value}:
                from . import state as STATE
                STATE.transition(record, DecisionStatus.PRESENTED.value,
                                 reason="re-presented on resume", actor="resume")
            self.gate.store.save(record, event="decision-rehosted")
            adapter.present(record, self.gate.store,
                            str((record.presentation or {}).get("challenge") or ""))
            done.append(record.decision_id)
        return {"status": "RESTORED", "host": host, "capability": capability.level,
                "restored": done, "same_questions": same_questions,
                "deduped": True}


def plan(change_dir: Path | str, current_host: str | None = None) -> dict:
    return ResumePlanner(change_dir, current_host=current_host).plan()
