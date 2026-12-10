"""Public dispatch next-step planner (host/model agnostic).

Four business states → one next_action. Host adapters only affect how
ASK/APPROVE are presented, never which action is chosen.
"""

from __future__ import annotations

from typing import Any

from .model import APPROVED_STATUSES, UNRESOLVED_STATUSES

# Kind taxonomy (decision_type values live in decision-matrix.json).
KIND_CLARIFICATION = "business_clarification"
KIND_PLAN_START = "plan_start_approval"
KIND_IMPL_AUTH = "implementation_authorization"

KIND_SET = {KIND_CLARIFICATION, KIND_PLAN_START, KIND_IMPL_AUTH}

NEXT_LOOKUP = "LOOKUP_REPO"
NEXT_ASK = "ASK_USER"
NEXT_SAVE_PENDING_APPROVAL = "SAVE_PENDING_THEN_APPROVE"
NEXT_PROCEED = "PROCEED"
NEXT_RESUME_QUESTION = "RESUME_SAME_QUESTION"


def classify_state(
    *,
    repo_answerable: bool = False,
    needs_user_choice: bool = False,
    acceptance_affecting: bool = False,
    approval_required_first: bool = False,
    info_sufficient: bool = False,
) -> str:
    """Return the public dispatch state name for logging/tests."""
    if info_sufficient and not needs_user_choice:
        return "info_sufficient"
    if repo_answerable and not needs_user_choice:
        return "repo_answerable"
    if approval_required_first and needs_user_choice and acceptance_affecting:
        return "approval_gated_question"
    if needs_user_choice and acceptance_affecting:
        return "needs_user_decision"
    if info_sufficient:
        return "info_sufficient"
    if repo_answerable:
        return "repo_answerable"
    return "needs_user_decision"


def next_action(
    *,
    repo_answerable: bool = False,
    needs_user_choice: bool = False,
    acceptance_affecting: bool = False,
    approval_required_first: bool = False,
    info_sufficient: bool = False,
    pending_approval_cleared: bool = False,
    unanswered_clarification: dict | None = None,
) -> dict[str, Any]:
    """Compute the single next step for the current business state.

    Priority (high → low):
    1. Resume unanswered clarification after approval cleared
    2. Info sufficient → proceed
    3. Repo can answer and no user choice → lookup
    4. Approval required before asking → save question, then approve
    5. Acceptance-affecting user choice → ask now
    6. Otherwise proceed (no minimum question count)
    """
    if unanswered_clarification and pending_approval_cleared:
        return {
            "next_action": NEXT_RESUME_QUESTION,
            "state": "resume_after_approval",
            "question_id": unanswered_clarification.get("decision_id"),
            "question": unanswered_clarification.get("question"),
            "reason": "approval cleared; restore the same pending clarification",
        }
    if unanswered_clarification and not pending_approval_cleared and approval_required_first:
        return {
            "next_action": NEXT_SAVE_PENDING_APPROVAL,
            "state": "approval_gated_question",
            "question_id": unanswered_clarification.get("decision_id"),
            "question": unanswered_clarification.get("question"),
            "reason": "approval still required; keep the saved question",
        }
    if info_sufficient and not needs_user_choice:
        return {
            "next_action": NEXT_PROCEED,
            "state": "info_sufficient",
            "reason": "information is sufficient; no minimum question quota",
        }
    if repo_answerable and not needs_user_choice:
        return {
            "next_action": NEXT_LOOKUP,
            "state": "repo_answerable",
            "reason": "answerable from repository; do not ask the user",
        }
    if needs_user_choice and acceptance_affecting and approval_required_first:
        return {
            "next_action": NEXT_SAVE_PENDING_APPROVAL,
            "state": "approval_gated_question",
            "reason": "save the clarification, obtain approval, then resume the same question",
        }
    if needs_user_choice and acceptance_affecting:
        return {
            "next_action": NEXT_ASK,
            "state": "needs_user_decision",
            "reason": "acceptance-affecting choice; ask immediately (do not treat recommendation as confirmed)",
        }
    return {
        "next_action": NEXT_PROCEED,
        "state": classify_state(
            repo_answerable=repo_answerable,
            needs_user_choice=needs_user_choice,
            acceptance_affecting=acceptance_affecting,
            approval_required_first=approval_required_first,
            info_sufficient=info_sufficient,
        ),
        "reason": "no blocking ambiguity; proceed",
    }


def latest_effective_decisions(records: list) -> dict[str, Any]:
    """Map fingerprint-stable keys → latest non-invalidated approved/answered decision.

    Invalidated / superseded records remain readable but are excluded from dispatch.
    """
    by_key: dict[str, Any] = {}
    ordered = sorted(records, key=lambda r: getattr(r, "updated_at", "") or "")
    for record in ordered:
        status = getattr(record, "status", "")
        if status in {"INVALIDATED", "CANCELLED", "EXPIRED"}:
            key = _record_key(record)
            if key in by_key and by_key[key].get("decision_id") == getattr(record, "decision_id", ""):
                del by_key[key]
            continue
        if status not in APPROVED_STATUSES and status not in {"APPLIED"}:
            # Keep unresolved clarifications visible separately; not "effective answers".
            continue
        key = _record_key(record)
        by_key[key] = {
            "decision_id": getattr(record, "decision_id", ""),
            "decision_type": getattr(record, "decision_type", ""),
            "status": status,
            "question": getattr(record, "question", ""),
            "accepted_scope": _accepted_scope(record),
            "record_kind": _record_kind(record),
            "boundary": _boundary(record),
            "updated_at": getattr(record, "updated_at", ""),
        }
    return by_key


def unanswered_clarifications(records: list) -> list[dict]:
    out = []
    for record in records:
        if getattr(record, "decision_type", "") not in {
            KIND_CLARIFICATION, "requirement_ambiguity", "requirement_scope",
            "acceptance_criteria_change",
        }:
            continue
        if getattr(record, "status", "") not in UNRESOLVED_STATUSES:
            continue
        out.append({
            "decision_id": record.decision_id,
            "decision_type": record.decision_type,
            "question": record.question,
            "status": record.status,
            "presentation": dict(getattr(record, "presentation", None) or {}),
        })
    return out


def _record_key(record) -> str:
    return "|".join([
        str(getattr(record, "change_id", "")),
        str(getattr(record, "decision_type", "")),
        str(getattr(record, "title", "")),
        str(getattr(record, "question", "")),
    ])


def _accepted_scope(record) -> dict:
    presentation = getattr(record, "presentation", None) or {}
    if isinstance(presentation.get("accepted_scope"), dict):
        return dict(presentation["accepted_scope"])
    response = None
    if hasattr(record, "latest_response"):
        response = record.latest_response()
    if isinstance(response, dict) and isinstance(response.get("accepted_scope"), dict):
        return dict(response["accepted_scope"])
    return {}


def _record_kind(record) -> str:
    presentation = getattr(record, "presentation", None) or {}
    kind = presentation.get("record_kind") or ""
    if kind:
        return str(kind)
    response = None
    if hasattr(record, "latest_response"):
        response = record.latest_response()
    if isinstance(response, dict) and response.get("record_kind"):
        return str(response["record_kind"])
    return "user_confirmed"


def _boundary(record) -> dict:
    presentation = getattr(record, "presentation", None) or {}
    if isinstance(presentation.get("boundary"), dict):
        return dict(presentation["boundary"])
    return {}
