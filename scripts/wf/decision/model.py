"""Host-agnostic decision records.

A *decision request* is the single unit that a human must answer before the
workflow may continue. It is independent of any host: the same record is
presented by ZCode, Cursor, Claude Code, Codex, Cline or a plain terminal.

The record deliberately stores *what* was decided and *how strongly* it was
attested, not "the popup was shown".  ``status`` is the state-machine value;
``responses[*].source``/``attestation`` is where the trust judgement lives.
"""

from __future__ import annotations

import hashlib
import json
import secrets
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def canon(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_canon(obj: Any) -> str:
    return sha256_text(canon(obj))


def new_id(prefix: str = "dec") -> str:
    return f"{prefix}-{secrets.token_hex(8)}"


class DecisionLevel(str, Enum):
    """L1 auto, L2 conditional human, L3 mandatory human (never bypassable)."""

    L1 = "L1"
    L2 = "L2"
    L3 = "L3"


LEVEL_ORDER = {"L1": 1, "L2": 2, "L3": 3}
HUMAN_LEVELS = {"L2", "L3"}


class DecisionStatus(str, Enum):
    PENDING = "PENDING"
    PRESENTED = "PRESENTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    RESEARCH_REQUESTED = "RESEARCH_REQUESTED"
    COMMENTED = "COMMENTED"
    APPLIED = "APPLIED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"
    INVALIDATED = "INVALIDATED"


APPROVED_STATUSES = {"APPROVED", "APPLIED"}
ACTIVE_STATUSES = {"PENDING", "PRESENTED", "COMMENTED"}
UNRESOLVED_STATUSES = {"PENDING", "PRESENTED", "COMMENTED", "RESEARCH_REQUESTED"}
TERMINAL_STATUSES = {"APPLIED", "REJECTED", "EXPIRED", "CANCELLED", "INVALIDATED"}


class ResponseAction(str, Enum):
    ACCEPT = "accept"          # accept the expert recommendation
    CHOOSE = "choose"          # pick a different option
    REJECT = "reject"          # refuse the proposal
    RESEARCH = "research"      # ask the expert to re-investigate
    COMMENT = "comment"        # free-form guidance, still unresolved

    @classmethod
    def parse(cls, value: str) -> "ResponseAction":
        try:
            return cls(str(value).strip().lower())
        except ValueError as exc:
            raise ValueError(f"unknown decision action: {value!r}") from exc


ACTION_TO_STATUS = {
    ResponseAction.ACCEPT: DecisionStatus.APPROVED,
    ResponseAction.CHOOSE: DecisionStatus.APPROVED,
    ResponseAction.REJECT: DecisionStatus.REJECTED,
    ResponseAction.RESEARCH: DecisionStatus.RESEARCH_REQUESTED,
    ResponseAction.COMMENT: DecisionStatus.COMMENTED,
}


class TrustLevel(str, Enum):
    """How strongly a response is attested.

    ``HOST_NATIVE``   - written by a host bridge that observed the native tool.
    ``HOST_MEDIATED`` - relayed by the host model after a native interaction.
    ``TERMINAL``      - answered directly on an interactive terminal.
    ``AGENT``         - a file/JSON written by the agent; untrusted for L3.
    ``NONE``          - no usable response.
    """

    HOST_NATIVE = "host-native"
    HOST_MEDIATED = "host-mediated"
    TERMINAL = "terminal"
    AGENT = "agent-mediated"
    NONE = "none"

    @classmethod
    def parse(cls, value: str) -> "TrustLevel":
        try:
            return cls(str(value).strip().lower())
        except ValueError as exc:
            raise ValueError(f"unknown trust level: {value!r}") from exc


class CapabilityLevel(str, Enum):
    H3 = "H3"  # native structured popup
    H2 = "H2"  # native interactive question/confirm
    H1 = "H1"  # structured chat / terminal confirmation
    H0 = "H0"  # no reliable human interaction

    @classmethod
    def parse(cls, value: str) -> "CapabilityLevel":
        try:
            return cls(str(value).strip().upper())
        except ValueError as exc:
            raise ValueError(f"unknown capability level: {value!r}") from exc


CAPABILITY_ORDER = {"H0": 0, "H1": 1, "H2": 2, "H3": 3}


RECORD_KINDS = frozenset({
    "user_confirmed",      # user explicitly confirmed this business choice
    "keep_status_quo",     # keep current behaviour / filter / policy
    "impl_suggestion",     # expert implementation suggestion (not a user requirement)
})


@dataclass
class DecisionOption:
    option_id: str
    label: str
    description: str = ""
    tradeoffs: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    is_recommended: bool = False
    # One option = one independent business choice. Extra claims belong elsewhere.
    record_kind: str = "user_confirmed"
    accepted_scope: dict = field(default_factory=dict)
    boundary: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "option_id": self.option_id,
            "label": self.label,
            "description": self.description,
            "tradeoffs": list(self.tradeoffs),
            "risks": list(self.risks),
            "is_recommended": bool(self.is_recommended),
            "record_kind": self.record_kind or "user_confirmed",
            "accepted_scope": dict(self.accepted_scope or {}),
            "boundary": dict(self.boundary or {}),
        }

    @classmethod
    def from_dict(cls, raw: dict) -> "DecisionOption":
        kind = str(raw.get("record_kind") or "user_confirmed")
        if kind not in RECORD_KINDS:
            kind = "user_confirmed"
        return cls(
            option_id=str(raw.get("option_id") or raw.get("id") or ""),
            label=str(raw.get("label") or raw.get("option_id") or ""),
            description=str(raw.get("description") or ""),
            tradeoffs=[str(x) for x in raw.get("tradeoffs") or []],
            risks=[str(x) for x in raw.get("risks") or []],
            is_recommended=bool(raw.get("is_recommended")),
            record_kind=kind,
            accepted_scope=dict(raw.get("accepted_scope") or {}),
            boundary=dict(raw.get("boundary") or {}),
        )


@dataclass
class DecisionRequest:
    decision_id: str
    run_id: str
    change_id: str
    phase: str
    task_id: str
    expert_role: str
    decision_type: str
    decision_level: str
    title: str
    question: str
    recommended_option: str = ""
    recommendation_reason: str = ""
    why_human: str = ""
    options: list[DecisionOption] = field(default_factory=list)
    tradeoffs: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    evidence_refs: list[str] = field(default_factory=list)
    affected_tasks: list[str] = field(default_factory=list)
    # Soft field: phases this unresolved clarification blocks (e.g. ["1"]).
    # Absent on old records → []. Opt-in; does not freeze all later work.
    blocks_phases: list[str] = field(default_factory=list)
    input_hash: str = ""
    gate_hash: str = ""
    status: str = DecisionStatus.PENDING.value
    created_at: str = field(default_factory=now_iso)
    updated_at: str = field(default_factory=now_iso)
    expires_at: str | None = None
    depends_on: list[str] = field(default_factory=list)
    merges: list[str] = field(default_factory=list)
    merged_into: str | None = None
    auto: bool = False
    presentation: dict = field(default_factory=dict)
    responses: list[dict] = field(default_factory=list)
    history: list[dict] = field(default_factory=list)
    host: str = ""
    adapter: str = ""
    record_sha256: str = ""
    signature: dict = field(default_factory=dict)
    # Soft fields for clarify/dispatch parity (absent on old records → defaults).
    supersedes: str = ""
    superseded_by: str = ""

    # ------------------------------------------------------------------ shape
    def payload(self) -> dict:
        """Everything that is signed/hashed (excludes the hash and signature)."""
        data = self.to_dict(omit=("record_sha256", "signature"))
        return data

    def to_dict(self, omit: tuple[str, ...] = ()) -> dict:
        raw = {
            "version": 1,
            "decision_id": self.decision_id,
            "run_id": self.run_id,
            "change_id": self.change_id,
            "phase": str(self.phase),
            "task_id": self.task_id,
            "expert_role": self.expert_role,
            "decision_type": self.decision_type,
            "decision_level": self.decision_level,
            "title": self.title,
            "question": self.question,
            "recommended_option": self.recommended_option,
            "recommendation_reason": self.recommendation_reason,
            "why_human": self.why_human,
            "options": [o.to_dict() for o in self.options],
            "tradeoffs": list(self.tradeoffs),
            "risks": list(self.risks),
            "evidence_refs": list(self.evidence_refs),
            "affected_tasks": list(self.affected_tasks),
            "blocks_phases": [str(x) for x in self.blocks_phases],
            "input_hash": self.input_hash,
            "gate_hash": self.gate_hash,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "expires_at": self.expires_at,
            "depends_on": list(self.depends_on),
            "merges": list(self.merges),
            "merged_into": self.merged_into,
            "auto": bool(self.auto),
            "presentation": dict(self.presentation),
            "responses": list(self.responses),
            "history": list(self.history),
            "host": self.host,
            "adapter": self.adapter,
            "record_sha256": self.record_sha256,
            "signature": dict(self.signature),
            "supersedes": self.supersedes or "",
            "superseded_by": self.superseded_by or "",
        }
        for key in omit:
            raw.pop(key, None)
        return raw

    @classmethod
    def from_dict(cls, raw: dict) -> "DecisionRequest":
        # Old records without supersedes/accepted_scope remain readable.
        return cls(
            decision_id=str(raw.get("decision_id") or ""),
            run_id=str(raw.get("run_id") or ""),
            change_id=str(raw.get("change_id") or ""),
            phase=str(raw.get("phase") or ""),
            task_id=str(raw.get("task_id") or ""),
            expert_role=str(raw.get("expert_role") or ""),
            decision_type=str(raw.get("decision_type") or ""),
            decision_level=str(raw.get("decision_level") or "L2"),
            title=str(raw.get("title") or ""),
            question=str(raw.get("question") or ""),
            recommended_option=str(raw.get("recommended_option") or ""),
            recommendation_reason=str(raw.get("recommendation_reason") or ""),
            why_human=str(raw.get("why_human") or ""),
            options=[DecisionOption.from_dict(o) for o in raw.get("options") or []],
            tradeoffs=[str(x) for x in raw.get("tradeoffs") or []],
            risks=[str(x) for x in raw.get("risks") or []],
            evidence_refs=[str(x) for x in raw.get("evidence_refs") or []],
            affected_tasks=[str(x) for x in raw.get("affected_tasks") or []],
            blocks_phases=[str(x) for x in raw.get("blocks_phases") or []],
            input_hash=str(raw.get("input_hash") or ""),
            gate_hash=str(raw.get("gate_hash") or ""),
            status=str(raw.get("status") or DecisionStatus.PENDING.value),
            created_at=str(raw.get("created_at") or now_iso()),
            updated_at=str(raw.get("updated_at") or now_iso()),
            expires_at=raw.get("expires_at"),
            depends_on=[str(x) for x in raw.get("depends_on") or []],
            merges=[str(x) for x in raw.get("merges") or []],
            merged_into=raw.get("merged_into"),
            auto=bool(raw.get("auto")),
            presentation=dict(raw.get("presentation") or {}),
            responses=list(raw.get("responses") or []),
            history=list(raw.get("history") or []),
            host=str(raw.get("host") or ""),
            adapter=str(raw.get("adapter") or ""),
            record_sha256=str(raw.get("record_sha256") or ""),
            signature=dict(raw.get("signature") or {}),
            supersedes=str(raw.get("supersedes") or ""),
            superseded_by=str(raw.get("superseded_by") or ""),
        )

    # ------------------------------------------------------------- semantics
    def fingerprint(self) -> str:
        """Dedupe key. Deliberately excludes run_id so a restart dedupes."""
        basis = {
            "change_id": self.change_id,
            "phase": str(self.phase),
            "task_id": self.task_id,
            "decision_type": self.decision_type,
            "title": self.title,
            "question": self.question,
            "options": [o.option_id for o in self.options],
            "input_hash": self.input_hash,
            "gate_hash": self.gate_hash,
        }
        return sha256_canon(basis)

    def is_approved(self) -> bool:
        return self.status in APPROVED_STATUSES

    def is_unresolved(self) -> bool:
        return self.status in UNRESOLVED_STATUSES

    def latest_response(self) -> dict | None:
        return self.responses[-1] if self.responses else None

    def option(self, option_id: str) -> DecisionOption | None:
        return next((o for o in self.options if o.option_id == option_id), None)

    def recommended(self) -> DecisionOption | None:
        return next((o for o in self.options if o.is_recommended),
                    self.option(self.recommended_option))

    def validate(self) -> list[str]:
        problems: list[str] = []
        if not self.decision_id:
            problems.append("decision_id missing")
        if not self.change_id:
            problems.append("change_id missing")
        if not self.decision_type:
            problems.append("decision_type missing")
        if self.decision_level not in LEVEL_ORDER:
            problems.append(f"decision_level {self.decision_level!r} outside L1/L2/L3")
        if not self.title:
            problems.append("title missing")
        if not self.question:
            problems.append("question missing")
        if not self.options:
            problems.append("no options")
        ids = [o.option_id for o in self.options]
        if len(ids) != len(set(ids)):
            problems.append("duplicate option ids")
        if self.recommended_option and self.recommended_option not in ids:
            problems.append("recommended_option is not one of the options")
        if sum(1 for o in self.options if o.is_recommended) > 1:
            problems.append("more than one recommended option")
        if self.decision_level in HUMAN_LEVELS and not self.why_human:
            problems.append("why_human missing for a human decision")
        return problems


@dataclass
class DecisionResponse:
    decision_id: str
    action: str
    responder: str
    source: str = TrustLevel.AGENT.value
    option_id: str = ""
    comment: str = ""
    reason: str = ""
    response_id: str = field(default_factory=lambda: new_id("resp"))
    nonce: str = field(default_factory=lambda: secrets.token_hex(8))
    challenge: str = ""
    at: str = field(default_factory=now_iso)
    identity_verified: bool = False
    attestation: dict = field(default_factory=dict)
    # Structured business value taken from the *chosen* option (never from
    # request-level recommended presentation).
    accepted_scope: dict = field(default_factory=dict)
    record_kind: str = ""
    boundary: dict = field(default_factory=dict)

    def trust(self) -> str:
        raw = self.attestation.get("trust") or self.source
        try:
            return TrustLevel.parse(raw).value
        except ValueError:
            return TrustLevel.AGENT.value

    def to_dict(self) -> dict:
        out = {
            "response_id": self.response_id,
            "decision_id": self.decision_id,
            "action": self.action,
            "option_id": self.option_id,
            "comment": self.comment,
            "reason": self.reason,
            "responder": self.responder,
            "source": self.source,
            "trust": self.trust(),
            "identity_verified": bool(self.identity_verified),
            "attestation": dict(self.attestation),
            "nonce": self.nonce,
            "challenge": self.challenge,
            "at": self.at,
        }
        if self.accepted_scope:
            out["accepted_scope"] = dict(self.accepted_scope)
        if self.record_kind:
            out["record_kind"] = self.record_kind
        if self.boundary:
            out["boundary"] = dict(self.boundary)
        return out
