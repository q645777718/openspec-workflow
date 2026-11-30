"""Cursor adapter (H1: structured chat / terminal confirmation).

Cursor does not expose a model-callable structured question tool in its public
surface.  We do not invent one; the decision is presented as structured chat.
"""

from __future__ import annotations

from .base import BridgeAdapter


class CursorAdapter(BridgeAdapter):
    host_id = "cursor"
    display_name = "Cursor structured chat"
    native_tool = None
    invocation = "terminal"
    instruction_template = (
        "Cursor 交互：在聊天中向用户展示结构化决策（不要自动选择）。\n"
        "标题：{title}\n推荐：{recommended}（{reason}）\n"
        "用户答复后运行：python3 scripts/decision_ctl.py respond "
        "--decision {decision_id} --action <accept|choose|reject|research|comment> "
        "--responder <name> --source host-mediated --adapter cursor --challenge {challenge}"
    )
