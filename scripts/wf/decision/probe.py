"""Real capability probing.

Rules:
* Never claim H2/H3 without a host marker and a named native tool.
* Version strings come from the actual binary when it exists; absent binaries
  are reported as ``None``, not fabricated.
* Unknown hosts degrade to H1 only when a real TTY exists, otherwise H0.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from .model import CapabilityLevel
from .spi import HostCapability

_HOST_ORDER = ("zcode", "cursor", "claude-code", "codex", "cline")

# Native capabilities we can name because they exist in the host's documented
# surface.  We never invent a tool that the host does not expose.
_NATIVE = {
    "zcode": ("H3", "AskUserQuestion", "host-model"),
    "cline": ("H2", "ask_followup_question", "host-model"),
    # Cursor / Claude Code / Codex do not expose a model-callable structured
    # question tool in their public surface; they use structured chat.
    "cursor": ("H1", None, "terminal"),
    "claude-code": ("H1", None, "terminal"),
    "codex": ("H1", None, "terminal"),
    "terminal": ("H1", None, "terminal"),
    "ci": ("H0", None, "none"),
    "unknown": ("H1", None, "terminal"),
}


def _parent_chain(max_depth: int = 6) -> list[str]:
    out: list[str] = []
    pid = os.getppid()
    for _ in range(max_depth):
        try:
            comm = subprocess.run(["ps", "-o", "comm=", "-p", str(pid)],
                                  capture_output=True, text=True, timeout=2).stdout.strip()
            if not comm:
                break
            out.append(comm)
            ppid = subprocess.run(["ps", "-o", "ppid=", "-p", str(pid)],
                                  capture_output=True, text=True, timeout=2).stdout.strip()
            if not ppid or ppid == "0":
                break
            pid = int(ppid)
        except (OSError, ValueError, subprocess.SubprocessError):
            break
    return out


def _version(command: str) -> str | None:
    if not shutil.which(command):
        return None
    try:
        proc = subprocess.run([command, "--version"], capture_output=True, text=True,
                              timeout=3)
        text = (proc.stdout or proc.stderr or "").strip().splitlines()
        return text[0][:120] if text else None
    except (OSError, subprocess.SubprocessError):
        return None


def _cline_extension(home: Path) -> str | None:
    roots = [home / ".vscode" / "extensions", home / ".vscode-insiders" / "extensions",
             home / ".cursor" / "extensions", home / ".windsurf" / "extensions"]
    for root in roots:
        if not root.is_dir():
            continue
        try:
            for entry in root.iterdir():
                name = entry.name.lower()
                if "claude-dev" in name or name.startswith("cline."):
                    return str(entry)
        except OSError:
            continue
    return None


def detect_host(environ: dict | None = None, parents: list[str] | None = None,
                home: str | None = None, interactive: bool | None = None) -> dict:
    env = os.environ if environ is None else environ
    parents = _parent_chain() if parents is None else parents
    home_path = Path(os.path.expanduser("~") if home is None else home)
    chain = " ".join(parents).lower()
    names = list(env.keys())
    tty = sys.stdin.isatty() if interactive is None else bool(interactive)

    def has_prefix(*prefixes):
        return any(name.startswith(p) for name in names for p in prefixes)

    evidence: list[str] = []
    host, confidence = "unknown", "low"
    if str(env.get("CI", "")).strip().lower() in ("1", "true", "yes"):
        host, confidence = "ci", "high"
        evidence.append("CI env")
    elif has_prefix("ZCODE_") or "zcode" in chain:
        host, confidence = "zcode", "high"
        evidence.append("ZCode env/process markers")
    elif has_prefix("CURSOR_") or "cursor" in chain:
        host, confidence = "cursor", "high"
        evidence.append("Cursor env/process markers")
    elif has_prefix("CLAUDE", "CLAUDECODE") or "claude" in chain:
        host, confidence = "claude-code", "high"
        evidence.append("Claude Code env/process markers")
    elif has_prefix("CODEX") or "codex" in chain:
        host, confidence = "codex", "high"
        evidence.append("Codex env/process markers")
    elif has_prefix("CLINE_") or "cline" in chain:
        host, confidence = "cline", "high"
        evidence.append("Cline env/process markers")
    else:
        ext = _cline_extension(home_path)
        if ext:
            host, confidence = "cline", "medium"
            evidence.append("Cline extension installed: " + ext)
        else:
            markers = [d for d in (".zcode", ".cursor", ".claude", ".codex")
                       if (home_path / d).is_dir()]
            if markers:
                evidence.append("home markers only: " + ",".join(markers))
            if tty:
                host, confidence = "terminal", "medium"
                evidence.append("interactive TTY")
    return {"host": host, "confidence": confidence, "evidence": evidence,
            "parent_chain": parents[:5], "interactive": tty}


def probe(host: str | None = None, *, environ: dict | None = None,
          parents: list[str] | None = None, home: str | None = None,
          interactive: bool | None = None) -> HostCapability:
    detected = detect_host(environ=environ, parents=parents, home=home,
                           interactive=interactive)
    host_id = host or detected["host"]
    if host_id == "ci":
        level, tool, invocation = _NATIVE["ci"]
    elif host_id in ("terminal", "unknown"):
        # H1 only when a real TTY exists; otherwise there is no human channel.
        level = "H1" if detected["interactive"] else "H0"
        tool, invocation = (None, "terminal") if level == "H1" else (None, "none")
    elif host_id in _NATIVE:
        level, tool, invocation = _NATIVE[host_id]
    else:
        level, tool, invocation = "H1" if detected["interactive"] else "H0", None, "terminal"
    evidence = list(detected["evidence"])
    if host and host != detected["host"]:
        evidence.append(f"adapter {host} probed explicitly; detected {detected['host']}")
    if host_id == "zcode":
        evidence.append("host exposes a structured question tool to the host model")
    if host_id == "cline":
        evidence.append("Cline exposes ask_followup_question to the host model")
    if level == "H0":
        evidence.append("no interactive human channel detected")
    version = None
    for cmd in ({"zcode": "zcode", "cursor": "cursor", "claude-code": "claude",
                 "codex": "codex", "cline": "cline"}.get(host_id),):
        if cmd:
            version = _version(cmd)
            break
    if host_id == "terminal":
        evidence.append("stdin isatty=" + str(detected["interactive"]))
    return HostCapability(
        host=host_id,
        level=level,
        confidence=detected["confidence"] if not host else "medium",
        adapter=host_id,
        native_tool=tool,
        invocation=invocation,
        version=version,
        interactive=detected["interactive"],
        evidence=tuple(evidence),
    )


def capability_rank(level: str) -> int:
    return {"H0": 0, "H1": 1, "H2": 2, "H3": 3}.get(str(level).upper(), 0)


def satisfies(capability: str, required_level: str) -> bool:
    """A human decision needs at least H1; L1 never needs a human."""
    if required_level == "L1":
        return True
    return capability_rank(capability) >= capability_rank(CapabilityLevel.H1.value)
