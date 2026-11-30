"""OpenAI Codex adapter (H1: structured chat / terminal confirmation)."""

from __future__ import annotations

from .base import BridgeAdapter


class CodexAdapter(BridgeAdapter):
    host_id = "codex"
    display_name = "Codex structured chat"
    native_tool = None
    invocation = "terminal"
    instruction_template = (
        "Codex 交互：在会话中展示结构化决策并等待用户确认。\n"
        "标题：{title}\n推荐：{recommended}（{reason}）\n"
        "用户确认后运行：python3 scripts/decision_ctl.py respond "
        "--decision {decision_id} --action <accept|choose|reject|research|comment> "
        "--responder <name> --source host-mediated --adapter codex --challenge {challenge}"
    )
