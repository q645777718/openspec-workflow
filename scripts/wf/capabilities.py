"""Effective capability policy.

Precedence: frozen constraints > mandatory workflow capabilities > project
policy > change applicability > task config. A missing (or quoted/false)
capability field on a current-profile change never disables a mandatory
capability. Only a declared legacy profile with an auditable, existing source
and a written migration reason may narrow it.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

MANDATORY = ("requirement_hardening", "codebase_aware", "decision_gate", "audit_evidence")
CURRENT_PROFILE = "current-2026-11"


def _read(change_dir) -> str:
    try:
        with open(os.path.join(change_dir, ".openspec.yaml"), encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _field(text: str, name: str) -> str | None:
    m = re.search(rf"^{name}\s*:\s*([^\s#]+)", text, re.M)
    if not m:
        return None
    return m.group(1).strip().strip("\"'")


LEGACY_SOURCE_PREFIXES = ("openspec/changes/archive/", "docs/adr/", "docs/testing/evidence/")


def _source_exists(change_dir, source: str) -> bool:
    """A legacy source must resolve to an auditable archived change / ADR.

    A mere existing file (e.g. README.md) is not a legal compatibility source.
    """
    if not source:
        return False
    candidate = Path(source)
    if candidate.is_absolute():
        resolved = candidate.resolve()
        roots = [Path(change_dir).resolve(), *Path(change_dir).resolve().parents]
    else:
        resolved, roots = None, []
        here = Path(change_dir).resolve()
        for base in [here, *here.parents][:8]:
            if (base / candidate).exists():
                resolved = (base / candidate).resolve()
                break
        if resolved is None:
            if Path.cwd().joinpath(candidate).exists():
                resolved = Path.cwd().joinpath(candidate).resolve()
    if resolved is None:
        return False
    # Determine the repo root: nearest ancestor that contains openspec/.
    root = None
    for base in [Path(change_dir).resolve(), *Path(change_dir).resolve().parents]:
        if (base / "openspec").is_dir():
            root = base
            break
    if root is None and (Path.cwd() / "openspec").is_dir():
        root = Path.cwd()
    rel = None
    for candidate_root in [root, Path.cwd()]:
        if candidate_root is None:
            continue
        try:
            rel = resolved.relative_to(candidate_root).as_posix()
            break
        except ValueError:
            continue
    if rel is None:
        return False
    if resolved.is_dir():
        rel = rel + "/"
    return any(rel.startswith(prefix) for prefix in LEGACY_SOURCE_PREFIXES)


def _legacy_valid(change_dir, profile: str, source: str, reason: str) -> bool:
    return (profile == "legacy" and bool(reason.strip())
            and _source_exists(change_dir, source))


def resolve(change_dir) -> dict:
    text = _read(change_dir)
    profile = (_field(text, "capability_profile") or "").strip()
    legacy_source = (_field(text, "legacy_source") or "").strip()
    legacy_reason = (_field(text, "legacy_reason") or "").strip()
    legacy = _legacy_valid(change_dir, profile, legacy_source, legacy_reason)
    out = {}
    for cap in MANDATORY:
        raw = _field(text, cap)
        explicit_off = raw is not None and raw.lower() == "false"
        if legacy:
            enabled = not explicit_off
            source = f"legacy:{legacy_source}"
        else:
            # Mandatory: missing, quoted, or false cannot turn it off on a current/unset profile.
            enabled = True
            if explicit_off:
                source = "mandatory-override"
            elif raw is not None and raw.lower() == "true":
                source = "change"
            else:
                source = "mandatory-default"
        out[cap] = {"enabled": enabled, "source": source, "mandatory": not legacy}
    out["_profile"] = profile or "unset"
    out["_legacy"] = legacy
    if profile == "legacy" and not legacy:
        out["_legacy_invalid"] = "legacy source must exist and legacy_reason must be non-empty"
    return out


def enabled(change_dir, cap: str) -> bool:
    return bool(resolve(change_dir).get(cap, {}).get("enabled"))


def is_current_profile(change_dir) -> bool:
    """Current and unset profiles are enforced; unset must fail closed.

    Historical changes must declare `capability_profile: legacy` with an
    existing `legacy_source` and a non-empty `legacy_reason`.
    """
    resolved = resolve(change_dir)
    if resolved.get("_legacy"):
        return False
    if resolved.get("_legacy_invalid"):
        return True
    return resolved.get("_profile") in ("unset", CURRENT_PROFILE)


def describe(change_dir) -> list[str]:
    resolved = resolve(change_dir)
    lines = [f"能力策略: profile={resolved['_profile']} legacy={resolved['_legacy']}"]
    if resolved.get("_legacy_invalid"):
        lines.append(f"  !! {resolved['_legacy_invalid']} ⇒ 按当前 profile 强制")
    for cap in MANDATORY:
        info = resolved[cap]
        lines.append(f"  {cap}: {'on' if info['enabled'] else 'off'} ({info['source']})")
    return lines
