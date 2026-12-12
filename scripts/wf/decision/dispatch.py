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
    2. Approval still required while a clarification is pending → save/keep
    3. Unanswered ledger clarification → ASK_USER (``--info-sufficient``
       cannot override; same decision_id must be restored)
    4. Info sufficient → proceed (only when no unanswered clarification)
    5. Repo can answer and no user choice → lookup
    6. Approval required before asking a *new* choice → save then approve
    7. Acceptance-affecting user choice → ask now
    8. Otherwise proceed (no minimum question count)
    """
    if unanswered_clarification and pending_approval_cleared:
        return {
            "next_action": NEXT_RESUME_QUESTION,
            "state": "resume_after_approval",
            "question_id": unanswered_clarification.get("decision_id"),
            "decision_id": unanswered_clarification.get("decision_id"),
            "question": unanswered_clarification.get("question"),
            "reason": "approval cleared; restore the same pending clarification",
        }
    if unanswered_clarification and not pending_approval_cleared and approval_required_first:
        return {
            "next_action": NEXT_SAVE_PENDING_APPROVAL,
            "state": "approval_gated_question",
            "question_id": unanswered_clarification.get("decision_id"),
            "decision_id": unanswered_clarification.get("decision_id"),
            "question": unanswered_clarification.get("question"),
            "reason": "approval still required; keep the saved question",
        }
    # Ledger-backed unanswered business clarifications block proceed even when
    # the caller claims info is sufficient or omits needs_user_choice flags.
    if unanswered_clarification:
        return {
            "next_action": NEXT_ASK,
            "state": "needs_user_decision",
            "question_id": unanswered_clarification.get("decision_id"),
            "decision_id": unanswered_clarification.get("decision_id"),
            "question": unanswered_clarification.get("question"),
            "reason": (
                "unanswered business clarification on the ledger; "
                "ask/restore the original question "
                f"(decision_id={unanswered_clarification.get('decision_id')})"
            ),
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
            "phase": str(getattr(record, "phase", "") or ""),
            "task_id": str(getattr(record, "task_id", "") or ""),
            "affected_tasks": list(getattr(record, "affected_tasks", None) or []),
            "blocks_phases": [str(x) for x in (
                getattr(record, "blocks_phases", None) or [])],
            "presentation": dict(getattr(record, "presentation", None) or {}),
        })
    return out


def pick_blocking_clarification(
    unanswered: list[dict],
    *,
    phase: str = "",
    task_id: str = "",
) -> dict | None:
    """Select the clarification that blocks *this* action — not every phase.

    - With ``task_id``: only block when the clarification lists that task in
      ``affected_tasks`` (or has the same ``task_id``). Unrelated tasks proceed.
    - Without ``task_id`` and with ``phase``: prefer same-phase unanswered, then
      unanswered that list this phase in ``blocks_phases``. Do **not** fall back
      to every Phase 0 unanswered (that would freeze Phase 1 on unrelated Qs).
    - Without ``task_id`` and without ``phase``: first unanswered (Phase 0 /sdd
      default query).
    """
    if not unanswered:
        return None
    if task_id:
        for u in unanswered:
            affected = list(u.get("affected_tasks") or [])
            if task_id in affected or str(u.get("task_id") or "") == task_id:
                return u
        return None
    if phase not in (None, ""):
        same = [u for u in unanswered if str(u.get("phase") or "") == str(phase)]
        if same:
            return same[0]
        cross = [
            u for u in unanswered
            if str(phase) in [str(x) for x in (u.get("blocks_phases") or [])]
        ]
        if cross:
            return cross[0]
        return None
    return unanswered[0]


def validate_clarification_atomicity(
    options: list[dict],
    presentation: dict | None,
) -> None:
    """Reject bundled multi-dimension scopes that cannot be one confirmation.

    One confirmable option ⇒ one top-level dimension key (nested objects under
    that key may hold a composite value such as a time window). Request-level
    ``accepted_scope`` with multiple top-level keys and no per-option scopes is
    the classic bundled anti-pattern and must not present as PRESENTED.
    """
    from ..errors import Rejected  # package-level errors (wf.errors)

    presentation = dict(presentation or {})
    req_scope = presentation.get("accepted_scope")
    if not isinstance(req_scope, dict):
        req_scope = {}
    opts = list(options or [])
    opts_with = [
        o for o in opts
        if isinstance(o.get("accepted_scope"), dict) and o.get("accepted_scope")
    ]
    req_keys = [k for k in req_scope.keys() if not str(k).startswith("_")]
    if req_keys and not opts_with and len(req_keys) > 1:
        raise Rejected(
            "bundled accepted_scope keys "
            f"{req_keys} must be split into independent clarifications "
            "or attached per-option; one confirmable choice = one dimension "
            f"(split e.g. {req_keys[0]!r} from {req_keys[1:]!r})"
        )
    if req_keys and opts_with:
        raise Rejected(
            "request-level accepted_scope conflicts with per-option scopes; "
            "remove --accepted-scope-json and put values on each --option JSON"
        )
    for o in opts_with:
        scope = o.get("accepted_scope") or {}
        keys = [k for k in scope.keys() if not str(k).startswith("_")]
        if len(keys) > 1:
            raise Rejected(
                f"option {o.get('option_id')!r}: accepted_scope has multiple "
                f"top-level keys {keys}; one option confirms one dimension "
                "(nest composite fields under a single policy key)"
            )


def _record_key(record) -> str:
    return "|".join([
        str(getattr(record, "change_id", "")),
        str(getattr(record, "decision_type", "")),
        str(getattr(record, "title", "")),
        str(getattr(record, "question", "")),
    ])


def _chosen_option(record):
    """Return the DecisionOption matching the latest choose/accept response."""
    response = None
    if hasattr(record, "latest_response"):
        response = record.latest_response()
    if not isinstance(response, dict):
        return None, None
    action = str(response.get("action") or "")
    if action not in {"choose", "accept"}:
        return response, None
    oid = str(response.get("option_id") or "")
    if not oid or not hasattr(record, "option"):
        return response, None
    return response, record.option(oid)


def _accepted_scope(record) -> dict:
    """Prefer the *chosen* option's scope over request-level presentation.

    Priority: response.accepted_scope → chosen option.accepted_scope →
    presentation (only when no choose/accept selected an option).
    Never let a recommended presentation scope override option B.
    """
    response, opt = _chosen_option(record)
    if isinstance(response, dict):
        scope = response.get("accepted_scope")
        if isinstance(scope, dict) and scope:
            return dict(scope)
        if opt is not None and isinstance(getattr(opt, "accepted_scope", None), dict):
            if opt.accepted_scope:
                return dict(opt.accepted_scope)
        # Chose an option with no structured scope → unverified (empty),
        # do not fall back to presentation (would re-introduce recommended A).
        if response.get("option_id"):
            return {}
    presentation = getattr(record, "presentation", None) or {}
    if isinstance(presentation.get("accepted_scope"), dict):
        return dict(presentation["accepted_scope"])
    return {}


def _record_kind(record) -> str:
    response, opt = _chosen_option(record)
    if isinstance(response, dict):
        if response.get("record_kind"):
            return str(response["record_kind"])
        if opt is not None and getattr(opt, "record_kind", None):
            return str(opt.record_kind)
        if response.get("option_id"):
            return "user_confirmed"
    presentation = getattr(record, "presentation", None) or {}
    kind = presentation.get("record_kind") or ""
    if kind:
        return str(kind)
    return "user_confirmed"


def _boundary(record) -> dict:
    response, opt = _chosen_option(record)
    if isinstance(response, dict):
        b = response.get("boundary")
        if isinstance(b, dict) and b:
            return dict(b)
        if opt is not None and isinstance(getattr(opt, "boundary", None), dict):
            if opt.boundary:
                return dict(opt.boundary)
        if response.get("option_id"):
            return {}
    presentation = getattr(record, "presentation", None) or {}
    if isinstance(presentation.get("boundary"), dict):
        return dict(presentation["boundary"])
    return {}
