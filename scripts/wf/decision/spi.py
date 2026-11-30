"""Host Interaction SPI and adapter registry.

The workflow core only sees this interface.  It never imports a host SDK, a
host tool name, or a host-specific file format.  Concrete adapters live in
``wf.decision.adapters`` and are discovered through the registry.

Important boundary: a Python subprocess cannot open a host's native UI.  For
host-model-only tools (e.g. ZCode's structured question tool) the adapter emits
an *interaction envelope*; the host agent performs the native interaction and
writes the response back through the adapter.  The controller enforces the pause
through the decision gate, so a host that fails to interact leaves the task
blocked rather than auto-approved.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .model import CapabilityLevel, DecisionRequest, now_iso, sha256_canon
from .store import DecisionStore


@dataclass(frozen=True)
class HostCapability:
    host: str
    level: str
    confidence: str
    adapter: str
    native_tool: str | None = None
    invocation: str = "none"  # host-model | host-bridge | terminal | none
    version: str | None = None
    interactive: bool = False
    evidence: tuple[str, ...] = ()
    probed_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        return {
            "host": self.host,
            "level": self.level,
            "confidence": self.confidence,
            "adapter": self.adapter,
            "native_tool": self.native_tool,
            "invocation": self.invocation,
            "version": self.version,
            "interactive": self.interactive,
            "evidence": list(self.evidence),
            "probed_at": self.probed_at,
        }

    @classmethod
    def from_dict(cls, raw: dict) -> "HostCapability":
        return cls(
            host=str(raw.get("host") or "unknown"),
            level=str(raw.get("level") or CapabilityLevel.H0.value),
            confidence=str(raw.get("confidence") or "low"),
            adapter=str(raw.get("adapter") or "generic"),
            native_tool=raw.get("native_tool"),
            invocation=str(raw.get("invocation") or "none"),
            version=raw.get("version"),
            interactive=bool(raw.get("interactive")),
            evidence=tuple(raw.get("evidence") or ()),
            probed_at=str(raw.get("probed_at") or now_iso()),
        )


@dataclass
class InteractionEnvelope:
    decision_id: str
    change_id: str
    host: str
    adapter: str
    capability: str
    mode: str
    native_tool: str | None
    request: dict
    challenge: str
    instruction: str
    response_file: str
    created_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        return {
            "kind": "human-decision-request",
            "version": 1,
            "decision_id": self.decision_id,
            "change_id": self.change_id,
            "host": self.host,
            "adapter": self.adapter,
            "capability": self.capability,
            "mode": self.mode,
            "native_tool": self.native_tool,
            "request": self.request,
            "challenge": self.challenge,
            "instruction": self.instruction,
            "response_file": self.response_file,
            "response_protocol": {
                "command": "python3 scripts/decision_ctl.py respond",
                "required": ["decision_id", "action", "responder", "challenge"],
                "actions": ["accept", "choose", "reject", "research", "comment"],
            },
            "created_at": self.created_at,
        }


class HostInteractionAdapter(ABC):
    host_id: str = "generic"
    display_name: str = "Generic"
    native_tool: str | None = None
    invocation: str = "none"

    @abstractmethod
    def probe(self) -> HostCapability:
        raise NotImplementedError

    @abstractmethod
    def present(self, request: DecisionRequest, store: DecisionStore,
                challenge: str) -> InteractionEnvelope:
        raise NotImplementedError

    def collect(self, decision_id: str, store: DecisionStore) -> dict | None:
        """Return a response payload written by the host bridge, if any."""
        return store.read_inbox(decision_id, "response")

    def instruction(self, request: DecisionRequest) -> str:
        rec = request.recommended_option or "(none)"
        return (
            f"需要你决策：{request.title}。推荐方案 {rec}。"
            "请通过宿主原生交互回答，或运行 decision_ctl.py respond。"
        )

    def describe(self) -> dict:
        return {"host_id": self.host_id, "display_name": self.display_name,
                "native_tool": self.native_tool, "invocation": self.invocation}


class HostAdapterRegistry:
    def __init__(self):
        self._adapters: dict[str, HostInteractionAdapter] = {}
        self._order: list[str] = []

    def register(self, adapter: HostInteractionAdapter) -> None:
        self._adapters[adapter.host_id] = adapter
        if adapter.host_id not in self._order:
            self._order.append(adapter.host_id)

    def extend(self, adapters: Iterable[HostInteractionAdapter]) -> None:
        for adapter in adapters:
            self.register(adapter)

    def get(self, host_id: str) -> HostInteractionAdapter | None:
        return self._adapters.get(host_id)

    def require(self, host_id: str) -> HostInteractionAdapter:
        adapter = self.get(host_id)
        if adapter is None:
            raise KeyError(f"no host adapter registered for {host_id!r}")
        return adapter

    def route(self, host_id: str) -> HostInteractionAdapter:
        return self.get(host_id) or self.get("generic") or _GENERIC_FALLBACK

    def hosts(self) -> list[str]:
        return list(self._order)

    def probe_all(self) -> list[dict]:
        return [self._adapters[h].probe().to_dict() for h in self._order]

    def matrix(self) -> list[dict]:
        return [{**a.describe(), "capability": a.probe().to_dict()}
                for a in (self._adapters[h] for h in self._order)]


class _GenericFallback(HostInteractionAdapter):
    host_id = "generic"
    display_name = "Generic terminal fallback"
    invocation = "terminal"

    def probe(self) -> HostCapability:
        return HostCapability(host="generic", level=CapabilityLevel.H1.value,
                              confidence="low", adapter="generic", invocation="terminal",
                              evidence=("registry fallback",))

    def present(self, request, store, challenge):
        return _write_envelope(self, request, store, challenge, CapabilityLevel.H1.value)


_GENERIC_FALLBACK = _GenericFallback()


def _write_envelope(adapter: HostInteractionAdapter, request: DecisionRequest,
                    store: DecisionStore, challenge: str, capability: str) -> InteractionEnvelope:
    envelope = InteractionEnvelope(
        decision_id=request.decision_id,
        change_id=request.change_id,
        host=adapter.host_id,
        adapter=adapter.host_id,
        capability=capability,
        mode="host-model-tool" if adapter.invocation == "host-model" else
             ("host-bridge" if adapter.invocation == "host-bridge" else "terminal"),
        native_tool=adapter.native_tool,
        request=request.to_dict(omit=("record_sha256", "signature")),
        challenge=challenge,
        instruction=adapter.instruction(request),
        response_file=str(store.inbox_path(request.decision_id, "response")),
    )
    payload = envelope.to_dict()
    store.write_inbox(request.decision_id, "request", payload)
    store.event("decision-presented", {
        "decision_id": request.decision_id,
        "host": adapter.host_id,
        "adapter": adapter.host_id,
        "capability": capability,
        "native_tool": adapter.native_tool,
        "challenge": challenge,
        "envelope_sha256": sha256_canon(payload),
    })
    return envelope


def default_registry() -> HostAdapterRegistry:
    """Import built-ins lazily to avoid import cycles."""
    from .adapters import BUILTIN_ADAPTERS, P1_ADAPTERS

    registry = HostAdapterRegistry()
    registry.extend(BUILTIN_ADAPTERS)
    registry.extend(P1_ADAPTERS)
    return registry
