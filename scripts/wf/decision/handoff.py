"""Structured decision handoff for expert-to-expert context.

Only decisions and their evidence cross the boundary.  Private expert sessions
are never included; this is the same rule as ``wf.context_governance``.
"""

from __future__ import annotations

from pathlib import Path

from .gate import DecisionGate
from .model import APPROVED_STATUSES, DecisionRequest


def collect(change_dir: Path | str, *, phase: str | int | None = None,
            task_id: str | None = None, gate: DecisionGate | None = None) -> list[dict]:
    gate = gate or DecisionGate(change_dir)
    rows = []
    for record in gate.store.find(change_id=Path(change_dir).name):
        if record.status not in APPROVED_STATUSES:
            continue
        if phase is not None and str(record.phase) != str(phase):
            continue
        if task_id is not None and record.task_id not in ("", task_id):
            continue
        response = record.latest_response() or {}
        rows.append({
            "decision_id": record.decision_id,
            "decision_type": record.decision_type,
            "decision_level": record.decision_level,
            "title": record.title,
            "outcome": response.get("action"),
            "option_id": response.get("option_id"),
            "reason": response.get("reason") or response.get("comment") or "",
            "responder": response.get("responder"),
            "trust": response.get("trust"),
            "input_hash": record.input_hash,
            "gate_hash": record.gate_hash,
            "evidence_refs": list(record.evidence_refs),
            "decided_at": response.get("at"),
        })
    return rows


def merge_into_handoff(handoff: dict, change_dir: Path | str, **kwargs) -> dict:
    """Merge approved decisions into an existing handoff bundle."""
    decisions = list(handoff.get("decisions") or [])
    existing = {d.get("decision_id") for d in decisions if isinstance(d, dict)}
    for row in collect(change_dir, **kwargs):
        if row["decision_id"] not in existing:
            decisions.append(row)
    bundle = dict(handoff)
    bundle["decisions"] = decisions
    return bundle


def as_text(rows: list[dict]) -> str:
    if not rows:
        return ""
    lines = ["## 已批准的人工决策（跨专家交接）"]
    for row in rows:
        lines.append(
            f"- [{row['decision_id']}] {row['decision_type']} ({row['decision_level']}): "
            f"{row['outcome']} {row.get('option_id') or ''} — {row.get('reason') or '无理由'}"
        )
    return "\n".join(lines)
