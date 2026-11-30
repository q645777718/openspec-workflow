"""Generic terminal adapter (H1 when a TTY exists, H0 otherwise)."""

from __future__ import annotations

from .base import BridgeAdapter


class TerminalAdapter(BridgeAdapter):
    host_id = "terminal"
    display_name = "Interactive terminal"
    native_tool = None
    invocation = "terminal"
    instruction_template = (
        "终端交互：向用户展示下列决策并等待其在终端确认。\n"
        "标题：{title}\n推荐：{recommended}（{reason}）\n"
        "运行：python3 scripts/decision_ctl.py respond "
        "--decision {decision_id} --action <accept|choose|reject|research|comment> "
        "--responder <name> --source terminal --adapter terminal --challenge {challenge}"
    )


class GenericAdapter(TerminalAdapter):
    host_id = "generic"
    display_name = "Generic fallback"


class CIAdapter(BridgeAdapter):
    host_id = "ci"
    display_name = "CI (no human channel)"
    native_tool = None
    invocation = "none"

    def instruction(self, request) -> str:
        return (
            "当前是 CI/无人类通道：不得自动批准。请停在 BLOCKED，"
            "由外部审批系统写入 decision response。"
        )
