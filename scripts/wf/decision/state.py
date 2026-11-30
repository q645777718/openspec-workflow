"""Decision state machine.

Only legal transitions are allowed.  The broker and gate both go through this
module, so an agent cannot move a request into ``APPROVED`` by editing a field:
the transition table plus the record hash (and optional HMAC) is the boundary.
"""

from __future__ import annotations

from .model import (
    ACTION_TO_STATUS, DecisionRequest, DecisionResponse, DecisionStatus,
    ResponseAction, now_iso,
)

S = DecisionStatus

# PENDING -> PRESENTED -> (APPROVED | REJECTED | RESEARCH_REQUESTED | COMMENTED)
# APPROVED -> APPLIED.  Every terminal-but-approved record can still be
# INVALIDATED when its input/gate hash drifts.
TRANSITIONS: dict[str, set[str]] = {
    S.PENDING.value: {
        S.PRESENTED.value, S.APPROVED.value, S.REJECTED.value,
        S.RESEARCH_REQUESTED.value, S.COMMENTED.value,
        S.EXPIRED.value, S.CANCELLED.value, S.INVALIDATED.value,
    },
    S.PRESENTED.value: {
        S.APPROVED.value, S.REJECTED.value, S.RESEARCH_REQUESTED.value,
        S.COMMENTED.value, S.EXPIRED.value, S.CANCELLED.value, S.INVALIDATED.value,
    },
    # A comment leaves the request unresolved but re-openable.
    S.COMMENTED.value: {
        S.PRESENTED.value, S.APPROVED.value, S.REJECTED.value,
        S.RESEARCH_REQUESTED.value, S.EXPIRED.value, S.CANCELLED.value,
        S.INVALIDATED.value,
    },
    S.APPROVED.value: {S.APPLIED.value, S.INVALIDATED.value},
    S.REJECTED.value: {S.INVALIDATED.value},
    S.RESEARCH_REQUESTED.value: {S.INVALIDATED.value, S.CANCELLED.value},
    S.APPLIED.value: {S.INVALIDATED.value},
    S.EXPIRED.value: set(),
    S.CANCELLED.value: set(),
    S.INVALIDATED.value: set(),
}

RESOLVED_STATUSES = {S.APPROVED.value, S.APPLIED.value}


class IllegalTransition(ValueError):
    pass


def can_transition(current: str, target: str) -> bool:
    return target in TRANSITIONS.get(current, set())


def transition(request: DecisionRequest, target: str, *, reason: str, actor: str = "controller") -> DecisionRequest:
    if target not in {s.value for s in DecisionStatus}:
        raise IllegalTransition(f"unknown decision status {target!r}")
    current = request.status
    if current == target:
        return request
    if not can_transition(current, target):
        raise IllegalTransition(f"illegal decision transition {current!r} -> {target!r}")
    request.history.append({"at": now_iso(), "from": current, "to": target,
                            "reason": reason, "actor": actor})
    request.status = target
    request.updated_at = now_iso()
    return request


def apply_response(request: DecisionRequest, response: DecisionResponse,
                   actor: str = "human") -> DecisionRequest:
    """Map an action to a state transition and append the response."""
    action = ResponseAction.parse(response.action)
    target = ACTION_TO_STATUS[action].value
    if request.status in {S.EXPIRED.value, S.CANCELLED.value, S.INVALIDATED.value}:
        raise IllegalTransition(f"decision already {request.status}")
    if action == ResponseAction.CHOOSE:
        if not response.option_id:
            raise ValueError("choose requires option_id")
        if request.option(response.option_id) is None:
            raise ValueError(f"unknown option {response.option_id!r}")
    if action == ResponseAction.ACCEPT:
        recommended = request.recommended()
        if recommended is None:
            raise ValueError("accept requires a recommended option")
        if not response.option_id:
            response.option_id = recommended.option_id
        if request.option(response.option_id) is None:
            raise ValueError(f"unknown option {response.option_id!r}")
    if action == ResponseAction.REJECT and not (response.reason or response.comment):
        raise ValueError("reject requires a reason or comment")
    transition(request, target, reason=f"action={action.value}", actor=actor)
    request.responses.append(response.to_dict())
    return request


def mark_applied(request: DecisionRequest, *, reason: str = "gate consumed approval") -> DecisionRequest:
    if request.status not in RESOLVED_STATUSES:
        raise IllegalTransition(f"only an approved decision can be applied ({request.status})")
    return transition(request, S.APPLIED.value, reason=reason)


def invalidate(request: DecisionRequest, *, reason: str) -> DecisionRequest:
    return transition(request, S.INVALIDATED.value, reason=reason)
