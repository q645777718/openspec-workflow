"""Built-in host adapters.

P0 hosts: ZCode, Cursor, Claude Code, OpenAI Codex, Cline.
P1 hosts share the structured-chat bridge until a real adapter is verified.
Custom adapters can be registered without touching the core.
"""

from __future__ import annotations

from ..spi import HostAdapterRegistry
from .base import BridgeAdapter
from .claude_code import ClaudeCodeAdapter
from .cline import ClineAdapter
from .codex import CodexAdapter
from .cursor import CursorAdapter
from .terminal import CIAdapter, GenericAdapter, TerminalAdapter
from .zcode import ZCodeAdapter

BUILTIN_ADAPTERS = (
    ZCodeAdapter(),
    CursorAdapter(),
    ClaudeCodeAdapter(),
    CodexAdapter(),
    ClineAdapter(),
    TerminalAdapter(),
    GenericAdapter(),
    CIAdapter(),
)


class StructuredChatAdapter(BridgeAdapter):
    """Adapter for P1 hosts (Roo Code, Windsurf, Copilot, Gemini CLI, OpenCode).

    These use the same structured-chat channel until a host-specific native tool
    is verified.  The capability probe still reports H1, never H2/H3.
    """

    def __init__(self, host_id: str, display_name: str):
        self.host_id = host_id
        self.display_name = display_name
        self.native_tool = None
        self.invocation = "terminal"


P1_ADAPTERS = tuple(
    StructuredChatAdapter(host, name) for host, name in (
        ("roo-code", "Roo Code structured chat"),
        ("windsurf", "Windsurf structured chat"),
        ("github-copilot", "GitHub Copilot structured chat"),
        ("gemini-cli", "Gemini CLI structured chat"),
        ("opencode", "OpenCode structured chat"),
    )
)


def register_custom(registry: HostAdapterRegistry, adapters) -> HostAdapterRegistry:
    registry.extend(adapters)
    return registry


__all__ = [
    "BUILTIN_ADAPTERS", "P1_ADAPTERS", "register_custom",
    "ZCodeAdapter", "CursorAdapter", "ClaudeCodeAdapter", "CodexAdapter",
    "ClineAdapter", "TerminalAdapter", "GenericAdapter", "CIAdapter",
    "StructuredChatAdapter",
]
