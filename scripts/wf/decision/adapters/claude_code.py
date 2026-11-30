"""Claude Code adapter (H1: structured chat / terminal confirmation)."""

from __future__ import annotations

from .base import BridgeAdapter


class ClaudeCodeAdapter(BridgeAdapter):
    host_id = "claude-code"
    display_name = "Claude Code structured chat"
    native_tool = None
    invocation = "terminal"
    instruction_template = (
        "Claude Code 交互：在会话中展示结构化决策并等待用户确认。\n"
        "标题：{title}\n推荐：{recommended}（{reason}）\n"
        "用户确认后运行：python3 scripts/decision_ctl.py respond "
        "--decision {decision_id} --action <accept|choose|reject|research|comment> "
        "--responder <name> --source host-mediated --adapter claude-code --challenge {challenge}"
    )
