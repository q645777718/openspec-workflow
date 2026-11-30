"""ZCode adapter (H3: native structured question tool).

The native tool is callable only by the host model.  This adapter therefore
emits the envelope and instructs the host model to call ``AskUserQuestion``.
It never pretends a Python process opened the popup.
"""

from __future__ import annotations

from .base import BridgeAdapter


class ZCodeAdapter(BridgeAdapter):
    host_id = "zcode"
    display_name = "ZCode structured question"
    native_tool = "AskUserQuestion"
    invocation = "host-model"
    instruction_template = (
        "ZCode 原生交互：请宿主模型调用结构化提问工具 AskUserQuestion，"
        "把下列选项原样展示给用户并等待选择。\n"
        "标题：{title}\n推荐：{recommended}（{reason}）\n"
        "用户选择后运行：python3 scripts/decision_ctl.py respond "
        "--decision {decision_id} --action <accept|choose|reject|research|comment> "
        "--responder <name> --source native-tool --adapter zcode "
        "--host-session <current-session-id> --challenge {challenge}"
    )
