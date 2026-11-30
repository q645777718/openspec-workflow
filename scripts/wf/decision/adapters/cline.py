"""Cline adapter (H2: native ask_followup_question, called by the Cline model)."""

from __future__ import annotations

from .base import BridgeAdapter


class ClineAdapter(BridgeAdapter):
    host_id = "cline"
    display_name = "Cline follow-up question"
    native_tool = "ask_followup_question"
    invocation = "host-model"
    instruction_template = (
        "Cline 原生交互：请宿主模型调用 ask_followup_question 展示下列决策选项。\n"
        "标题：{title}\n推荐：{recommended}（{reason}）\n"
        "用户选择后运行：python3 scripts/decision_ctl.py respond "
        "--decision {decision_id} --action <accept|choose|reject|research|comment> "
        "--responder <name> --source native-tool --adapter cline --challenge {challenge}"
    )
