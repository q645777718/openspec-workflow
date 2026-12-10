"""Unified, host-agnostic human decision subsystem.

Public entry points::

    from wf.decision import (DecisionBroker, DecisionGate, DecisionPolicy,
                             DecisionStore, HostAdapterRegistry, default_registry)

The core never imports a host SDK.  Host-specific behaviour lives in
``wf.decision.adapters`` and is reached through the SPI/registry.
"""

from .broker import DecisionBroker, brief
from .gate import (DecisionGate, Verdict, check, load_config, open_policy,
                   open_store, store_root, write_config)
from .handoff import collect as collect_handoff, merge_into_handoff
from .model import (APPROVED_STATUSES, ACTIVE_STATUSES, UNRESOLVED_STATUSES,
                    CapabilityLevel, DecisionLevel, DecisionOption,
                    DecisionRequest, DecisionResponse, DecisionStatus,
                    ResponseAction, TrustLevel, canon, new_id, now_iso,
                    sha256_canon)
from .policy import DecisionPolicy, PolicyError, Resolved
from .probe import capability_rank, detect_host, probe, satisfies
from .resume import ResumePlanner, plan as resume_plan
from . import dispatch as dispatch_next
from .spi import (HostAdapterRegistry, HostCapability, HostInteractionAdapter,
                  InteractionEnvelope, default_registry)
from .store import DecisionStore, StoreCorrupt

__all__ = [
    "DecisionBroker", "brief", "DecisionGate", "Verdict", "check", "load_config",
    "open_policy", "open_store", "store_root", "write_config", "collect_handoff",
    "merge_into_handoff", "DecisionLevel", "DecisionStatus", "DecisionRequest",
    "DecisionResponse", "DecisionOption", "ResponseAction", "TrustLevel",
    "CapabilityLevel", "canon", "new_id", "now_iso", "sha256_canon",
    "APPROVED_STATUSES", "ACTIVE_STATUSES", "UNRESOLVED_STATUSES", "DecisionPolicy",
    "PolicyError", "Resolved", "detect_host", "probe", "satisfies",
    "capability_rank", "ResumePlanner", "resume_plan", "HostAdapterRegistry",
    "HostCapability", "HostInteractionAdapter", "InteractionEnvelope",
    "DecisionStore", "StoreCorrupt", "default_registry", "dispatch_next",
]
