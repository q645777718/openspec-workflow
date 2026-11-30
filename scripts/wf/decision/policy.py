"""Decision Policy Engine.

Maps a ``decision_type`` plus a context to an enforcement level:

* ``L1`` - the expert may decide; no user-facing request is created.
* ``L2`` - a human decision is required *when* an escalation trigger fires.
* ``L3`` - a human decision is always required; never bypassable.

The matrix is data (``templates/decision-matrix.json``), not prose, so the
trigger-point audit is reproducible and can be diffed.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .model import (CAPABILITY_ORDER, HUMAN_LEVELS, LEVEL_ORDER, CapabilityLevel,
                    DecisionLevel, TrustLevel)

DEFAULT_MATRIX = Path(__file__).resolve().parents[3] / "templates" / "decision-matrix.json"


class PolicyError(ValueError):
    pass


@dataclass(frozen=True)
class Resolved:
    decision_type: str
    level: str
    why_human: str
    title: str
    spec: dict
    escalated_by: tuple[str, ...] = ()


class DecisionPolicy:
    def __init__(self, matrix_path: Path | str | None = None, raw: dict | None = None):
        if raw is None:
            path = Path(matrix_path) if matrix_path else DEFAULT_MATRIX
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise PolicyError(f"cannot load decision matrix: {exc}") from exc
        self.raw = raw
        self.types: dict[str, dict] = raw.get("types") or {}
        self.trust: dict = raw.get("trust") or {}
        self.timeouts: dict = raw.get("timeouts") or {}
        self.phase_requirements: dict[str, list[str]] = {
            str(k): list(v or []) for k, v in (raw.get("phase_requirements") or {}).items()
        }
        problems = self.validate()
        if problems:
            raise PolicyError("; ".join(problems))

    # ------------------------------------------------------------------ audit
    def validate(self) -> list[str]:
        problems = []
        if not self.types:
            problems.append("matrix has no decision types")
        for name, spec in self.types.items():
            level = spec.get("default_level")
            if level not in LEVEL_ORDER:
                problems.append(f"{name}: default_level {level!r} outside L1/L2/L3")
            if level in HUMAN_LEVELS and not spec.get("why_human"):
                problems.append(f"{name}: why_human missing for {level}")
            if not spec.get("phases"):
                problems.append(f"{name}: phases missing")
            for trigger in spec.get("escalate_if") or []:
                if trigger not in (self.raw.get("escalation_keys") or []):
                    problems.append(f"{name}: unknown escalation key {trigger!r}")
        for phase, types in self.phase_requirements.items():
            for name in types:
                if name not in self.types:
                    problems.append(f"phase {phase}: unknown decision type {name!r}")
        return problems

    # ---------------------------------------------------------------- resolve
    def resolve(self, decision_type: str, context: dict | None = None) -> Resolved:
        if decision_type not in self.types:
            raise PolicyError(f"unknown decision_type {decision_type!r}; "
                              "add it to templates/decision-matrix.json")
        spec = self.types[decision_type]
        context = context or {}
        level = spec.get("default_level") or "L1"
        fired: list[str] = []
        for trigger in spec.get("escalate_if") or []:
            if context.get(trigger):
                fired.append(trigger)
        if fired:
            level = "L3"
        # An explicit safety override can only make a decision stricter.
        requested = context.get("decision_level")
        if requested in LEVEL_ORDER and LEVEL_ORDER[requested] > LEVEL_ORDER[level]:
            level = requested
        return Resolved(
            decision_type=decision_type,
            level=level,
            why_human=str(spec.get("why_human") or ""),
            title=str(spec.get("title") or decision_type),
            spec=spec,
            escalated_by=tuple(fired),
        )

    def requires_human(self, level: str) -> bool:
        return level in HUMAN_LEVELS

    def phase_requirements_for(self, phase: str | int) -> list[str]:
        return list(self.phase_requirements.get(str(phase), []))

    def timeout_for(self, level: str) -> int:
        if level == "L3":
            return int(self.timeouts.get("L3_seconds") or 7200)
        return int(self.timeouts.get("default_seconds") or 3600)

    def type_spec(self, decision_type: str) -> dict:
        return self.types.get(decision_type) or {}

    def describe(self) -> list[dict]:
        rows = []
        for name, spec in self.types.items():
            rows.append({
                "decision_type": name,
                "title": spec.get("title"),
                "default_level": spec.get("default_level"),
                "phases": spec.get("phases"),
                "owners": spec.get("owners"),
                "escalate_if": spec.get("escalate_if"),
                "why_human": spec.get("why_human"),
            })
        return rows

    # ------------------------------------------------------------------ trust
    def allowed_trust(self, level: str) -> set[str]:
        key = "L3_allowed" if level == "L3" else "L2_allowed"
        return set(self.trust.get(key) or ["host-native", "host-mediated", "terminal"])

    def trust_ok(self, level: str, trust: str, *, identity_verified: bool = False) -> bool:
        if level == "L1":
            return True
        if level == "L3" and identity_verified and self.trust.get("L3_identity_override", True):
            return True
        return trust in self.allowed_trust(level)

    def hash_binding_required(self, level: str) -> bool:
        return level in set(self.trust.get("require_hash_binding") or ["L3"])

    def adapter_match_required(self, level: str) -> bool:
        return level in set(self.trust.get("require_adapter_match") or ["L2", "L3"])

    # ------------------------------------------------------------- capability
    @staticmethod
    def capability_satisfies_decision(capability: str, level: str) -> bool:
        """H0 cannot satisfy a human decision; H1+ can (with explicit degradation)."""
        if level == "L1":
            return True
        return CAPABILITY_ORDER.get(capability, 0) >= CAPABILITY_ORDER[CapabilityLevel.H1.value]

    @staticmethod
    def is_human_level(level: str) -> bool:
        return level in HUMAN_LEVELS

    @staticmethod
    def trust_from_source(source: str) -> str:
        try:
            return TrustLevel.parse(source).value
        except ValueError:
            return TrustLevel.AGENT.value
