"""Effective capability policy.

Precedence: frozen constraints > mandatory workflow capabilities > project
policy > change applicability > task config. A missing (or quoted/false)
capability field on a current-profile change never disables a mandatory
capability.

Historical compatibility is *not* self-declared. A change that declares
``capability_profile: legacy`` still gets every mandatory capability unless a
repo-level, HMAC-signed registry entry names that exact change, workspace and
capability subset. The registry is controller-owned
(``openspec/legacy-registry.json`` + ``.flow/legacy/registry.key``); editing a
change's own ``.openspec.yaml`` can request compatibility but cannot grant it.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import tempfile
import time
from pathlib import Path

MANDATORY = ("requirement_hardening", "codebase_aware", "decision_gate", "audit_evidence")
CURRENT_PROFILE = "current-2026-11"

REGISTRY_REL = Path("openspec") / "legacy-registry.json"
REGISTRY_KEY_REL = Path(".flow") / "legacy" / "registry.key"
KEY_ENV_RAW = "OPENSPEC_LEGACY_HMAC_KEY"
KEY_ENV_FILE = "OPENSPEC_LEGACY_HMAC_KEY_FILE"
SIG_ALG = "hmac-sha256"
REGISTRY_VERSION = 1
REGISTRY_KIND = "legacy-capability-registry"

# A compatibility source is evidence of history, never an authorization. It
# must still live under a repository-controlled history location.
ALLOWED_SOURCES = ("openspec/changes/archive/", "docs/adr/", "docs/testing/evidence/")

ENTRY_FIELDS = ("change", "source", "caps", "reason", "approved_by",
                "repo_root", "registered_at", "signature")


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _canon(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _key_id(key: bytes) -> str:
    return hashlib.sha256(key).hexdigest()[:16]


def _sign_payload(payload: dict, key: bytes) -> dict:
    value = hmac.new(key, _canon(payload).encode("utf-8"), hashlib.sha256).hexdigest()
    return {"alg": SIG_ALG, "key_id": _key_id(key), "value": value}


def _entry_payload(entry: dict) -> dict:
    return {k: v for k, v in entry.items() if k != "signature"}


def _read(change_dir) -> str:
    try:
        with open(os.path.join(change_dir, ".openspec.yaml"), encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _field(text: str, name: str) -> str | None:
    m = re.search(rf"^{re.escape(name)}\s*:\s*([^\s#]+)", text, re.M)
    if not m:
        return None
    return m.group(1).strip().strip("\"'")


# --------------------------------------------------------------- repo scope
def repo_root(change_dir) -> Path | None:
    """Nearest ancestor that owns an ``openspec/`` tree (the registry scope)."""
    here = Path(change_dir).resolve()
    for base in [here, *here.parents]:
        if (base / "openspec").is_dir():
            return base
    return None


def registry_path(repo_root_path) -> Path:
    return Path(repo_root_path) / REGISTRY_REL


def _key_from_env() -> bytes | None:
    raw = os.environ.get(KEY_ENV_RAW)
    if raw:
        return raw.encode("utf-8")
    path = os.environ.get(KEY_ENV_FILE)
    if path:
        candidate = Path(path)
        if not candidate.is_file():
            raise ValueError(f"{KEY_ENV_FILE} points to a missing key file: {path}")
        return candidate.read_bytes()
    return None


def _load_key(repo_root_path, *, create: bool) -> bytes | None:
    key = _key_from_env()
    if key:
        return key
    path = Path(repo_root_path) / REGISTRY_KEY_REL
    if path.is_file():
        return path.read_bytes()
    if not create:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    key = os.urandom(32)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(key)
        fh.flush()
        os.fsync(fh.fileno())
    return key


def _atomic_write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-legacy-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2, sort_keys=True)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _read_registry(repo_root_path) -> tuple[dict | None, str | None]:
    path = registry_path(repo_root_path)
    if not path.is_file():
        return None, "trusted legacy registry is missing"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"trusted legacy registry is unreadable ({type(exc).__name__})"
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        return None, "trusted legacy registry is malformed"
    return data, None


def _source_exists(repo_root_path, source: str) -> bool:
    if not source:
        return False
    candidate = Path(source)
    resolved = (Path(repo_root_path) / candidate) if not candidate.is_absolute() else candidate
    try:
        resolved = resolved.resolve()
        rel = resolved.relative_to(Path(repo_root_path).resolve()).as_posix()
    except (OSError, ValueError):
        return False
    if not resolved.exists():
        return False
    if resolved.is_dir():
        rel = rel + "/"
    return any(rel.startswith(prefix) for prefix in ALLOWED_SOURCES)


def _expired(entry: dict) -> bool:
    expires = entry.get("expires_at")
    if not expires:
        return False
    return str(expires) <= _now()


def _verify_entry(entry: dict, key: bytes, repo_root_path) -> str | None:
    missing = [f for f in ENTRY_FIELDS if f not in entry]
    if missing:
        return f"missing fields {','.join(missing)}"
    signature = entry.get("signature")
    if not isinstance(signature, dict):
        return "signature is missing or not an object"
    if signature.get("alg") != SIG_ALG:
        return "unsupported signature algorithm"
    if signature.get("key_id") != _key_id(key):
        return "signature key id mismatch"
    want = _sign_payload(_entry_payload(entry), key)
    if not hmac.compare_digest(str(signature.get("value") or ""),
                               str(want.get("value") or "")):
        return "signature mismatch"
    try:
        bound_root = Path(str(entry.get("repo_root"))).resolve()
    except (OSError, ValueError):
        return "invalid repo_root binding"
    if bound_root != Path(repo_root_path).resolve():
        return "repo_root binding mismatch (entry belongs to another workspace)"
    change = str(entry.get("change") or "")
    if not change or change != change.strip() or "/" in change or "\\" in change:
        return "invalid change id"
    if not _source_exists(repo_root_path, str(entry.get("source") or "")):
        return "source is not an existing archived change / ADR / evidence file"
    if not str(entry.get("reason") or "").strip():
        return "missing migration reason"
    if not str(entry.get("approved_by") or "").strip():
        return "missing approver"
    caps = entry.get("caps")
    if not isinstance(caps, list) or not caps:
        return "caps must be a non-empty list"
    if any(cap not in MANDATORY for cap in caps):
        return "caps contains an unknown capability"
    if _expired(entry):
        return "entry expired"
    return None


def _legacy_authorization(change_dir, profile: str) -> tuple[dict | None, str | None]:
    if profile != "legacy":
        return None, None
    if not Path(change_dir).is_dir():
        return None, "change directory does not exist"
    root = repo_root(change_dir)
    if root is None:
        return None, "no repository root with openspec/ (legacy registry cannot be located)"
    registry, problem = _read_registry(root)
    if registry is None:
        return None, problem
    try:
        key = _load_key(root, create=False)
    except (OSError, ValueError) as exc:
        return None, f"trusted legacy registry key is unavailable ({type(exc).__name__})"
    if not key:
        return None, "trusted legacy registry key is unavailable"
    name = Path(change_dir).resolve().name
    last_problem = f"no trusted legacy registry entry for change {name}"
    for entry in registry.get("entries", []):
        if not isinstance(entry, dict) or entry.get("change") != name:
            continue
        problem = _verify_entry(entry, key, root)
        if problem:
            last_problem = f"legacy registry entry for {name}: {problem}"
            continue
        return {"caps": set(entry["caps"]), "source": entry["source"],
                "reason": entry["reason"], "entry": entry}, None
    return None, last_problem


def register_legacy(repo_root_path, *, change: str, source: str, caps, reason: str,
                    approved_by: str, expires_at: str | None = None) -> dict:
    """Append one signed compatibility entry. Controller/operator API only.

    A plain HMAC signature proves that a holder of the controller key issued the
    entry and that the entry was not modified; it does **not** prove a human's
    identity. Deployments that need identity must supply the key through
    ``OPENSPEC_LEGACY_HMAC_KEY``/``_FILE`` from a protected location.
    """
    root = Path(repo_root_path).resolve()
    if not (root / "openspec").is_dir():
        raise ValueError("repo_root must contain openspec/")
    name = str(change or "").strip()
    if not name or "/" in name or "\\" in name:
        raise ValueError("change must be a bare change id")
    if not (root / "openspec" / "changes" / name).is_dir():
        raise ValueError(f"registered change does not exist: {name}")
    caps = list(dict.fromkeys(caps or []))
    if not caps or any(cap not in MANDATORY for cap in caps):
        raise ValueError(f"caps must be a non-empty subset of {MANDATORY}")
    if not _source_exists(root, source):
        raise ValueError("source must be an existing archived change / ADR / evidence file")
    if not str(reason or "").strip():
        raise ValueError("reason is required")
    if not str(approved_by or "").strip():
        raise ValueError("approved_by is required")
    try:
        key = _load_key(root, create=True)
    except (OSError, ValueError) as exc:
        raise ValueError(f"registry key unavailable ({type(exc).__name__})") from exc
    if not key:
        raise ValueError("no registry key available")
    data, problem = _read_registry(root)
    if data is None:
        if "missing" in (problem or ""):
            data = {"version": REGISTRY_VERSION, "kind": REGISTRY_KIND, "entries": []}
        else:
            raise ValueError(problem or "registry unreadable")
    entry = {
        "change": name,
        "source": str(source),
        "caps": caps,
        "reason": str(reason),
        "approved_by": str(approved_by),
        "repo_root": str(root),
        "registered_at": _now(),
        "expires_at": expires_at,
    }
    entry["signature"] = _sign_payload(entry, key)
    data["entries"].append(entry)
    _atomic_write(registry_path(root), data)
    return entry


def verify_registry(repo_root_path) -> dict:
    """Read-only inventory: per-entry validity for operators and audit."""
    root = Path(repo_root_path).resolve()
    registry, problem = _read_registry(root)
    if registry is None:
        return {"ok": False, "problem": problem, "entries": []}
    try:
        key = _load_key(root, create=False)
    except (OSError, ValueError) as exc:
        return {"ok": False,
                "problem": f"registry key unavailable ({type(exc).__name__})",
                "entries": []}
    if not key:
        return {"ok": False, "problem": "registry key unavailable", "entries": []}
    rows = []
    for entry in registry.get("entries", []):
        change = (entry or {}).get("change") if isinstance(entry, dict) else None
        err = _verify_entry(entry, key, root) if isinstance(entry, dict) else "not an object"
        rows.append({"change": change, "ok": err is None, "problem": err})
    return {"ok": all(r["ok"] for r in rows), "problem": None, "entries": rows}


# ------------------------------------------------------------------- policy
def resolve(change_dir) -> dict:
    text = _read(change_dir)
    profile = (_field(text, "capability_profile") or "").strip()
    authorization, invalid = _legacy_authorization(change_dir, profile)
    legacy = authorization is not None
    legacy_caps = authorization["caps"] if authorization else set()
    out = {}
    for cap in MANDATORY:
        raw = _field(text, cap)
        explicit_off = raw is not None and raw.lower() == "false"
        if legacy and cap in legacy_caps and explicit_off:
            enabled, source = False, f"legacy:{authorization['source']}"
        else:
            enabled = True
            if explicit_off:
                source = "mandatory-override"
            elif raw is not None and raw.lower() == "true":
                source = "change"
            elif legacy:
                source = "legacy-kept-mandatory"
            else:
                source = "mandatory-default"
        out[cap] = {"enabled": enabled, "source": source,
                    "mandatory": not (legacy and cap in legacy_caps)}
    out["_profile"] = profile or "unset"
    out["_legacy"] = legacy
    out["_legacy_caps"] = sorted(legacy_caps)
    if profile == "legacy" and not legacy:
        out["_legacy_invalid"] = invalid or "legacy profile is not authorized by the trusted registry"
    return out


def enabled(change_dir, cap: str) -> bool:
    return bool(resolve(change_dir).get(cap, {}).get("enabled"))


def is_current_profile(change_dir) -> bool:
    """Whether the decision gate must still be enforced for this change.

    A registered legacy change may disable ``decision_gate`` explicitly and
    narrowly; everything else (including a fully unregistered legacy claim)
    keeps enforcement on.
    """
    return bool(resolve(change_dir).get("decision_gate", {}).get("enabled", True))


def describe(change_dir) -> list[str]:
    resolved = resolve(change_dir)
    lines = [f"能力策略: profile={resolved['_profile']} legacy={resolved['_legacy']}"
             + (f" caps={resolved.get('_legacy_caps')}" if resolved["_legacy"] else "")]
    if resolved.get("_legacy_invalid"):
        lines.append(f"  !! {resolved['_legacy_invalid']} ⇒ 按当前 profile 强制")
    for cap in MANDATORY:
        info = resolved[cap]
        lines.append(f"  {cap}: {'on' if info['enabled'] else 'off'} ({info['source']})")
    return lines
