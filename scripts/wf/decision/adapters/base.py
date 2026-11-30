"""Shared bridge adapter: writes an interaction envelope, reads a response file."""

from __future__ import annotations

from ..probe import probe as probe_host
from ..model import DecisionRequest
from ..spi import HostCapability, HostInteractionAdapter, InteractionEnvelope, _write_envelope
from ..store import DecisionStore


class BridgeAdapter(HostInteractionAdapter):
    host_id = "generic"
    display_name = "Generic bridge"
    native_tool = None
    invocation = "terminal"
    instruction_template = (
        "需要人工决策：{title}。\n"
        "推荐：{recommended}（{reason}）。\n"
        "请让用户选择后运行：python3 scripts/decision_ctl.py respond "
        "--decision {decision_id} --action <accept|choose|reject|research|comment> "
        "--responder <name> --source {source} --adapter {host} --challenge {challenge}"
    )

    def probe(self) -> HostCapability:
        return probe_host(self.host_id)

    def present(self, request: DecisionRequest, store: DecisionStore,
                challenge: str) -> InteractionEnvelope:
        return _write_envelope(self, request, store, challenge, self.probe().level)

    def instruction(self, request: DecisionRequest) -> str:
        return self.instruction_template.format(
            title=request.title,
            recommended=request.recommended_option or "(none)",
            reason=request.recommendation_reason or "无",
            decision_id=request.decision_id,
            source="native-tool" if self.invocation == "host-model" else "host-mediated",
            host=self.host_id,
            challenge=(request.presentation or {}).get("challenge", "<challenge>"),
        )
