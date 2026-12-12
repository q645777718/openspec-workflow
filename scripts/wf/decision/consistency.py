"""Decision → ticket/acceptance consistency (refs + boundaries + accepted_scope).

Never treat matching IDs alone as semantic agreement. Compare accepted
boundaries (numeric last_accept/first_reject, set members) and accepted_scope
business values against what tickets/samples declare.

Ticket contract (selective inheritance):
  * Recognized boundary keys on the artifact declare which *boundary*
    dimensions that ticket inherits from the decision.
  * Non-empty accepted_scope keys on the artifact declare which *business*
    dimensions that ticket inherits.
  * A multi-dimension decision does not force every related ticket to copy
    every key — a numeric-only ticket that selectively inherits boundary
    dims and omits accepted_scope is 「本票未承接」for scope.
  * Empty / unrecognized-only boundary that still refs a constrained
    decision cannot sneak past by ID alone, and cannot dodge required
    accepted_scope by stuffing unrelated keys into boundary.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .dispatch import latest_effective_decisions
from .model import APPROVED_STATUSES


# Artifacts scanned by verify.py decision-consistency and ticket accept gates.
ARTIFACT_RELS = (
    "execution-contract.md",
    "acceptance-samples.md",
    "tasks.md",
    "evidence/decision-consistency.json",
    "evidence/tickets.json",
)

_NUMERIC_KEYS = ("last_accept", "first_reject")
_SET_KEYS = ("members", "set")


def load_artifact_decisions(path: Path | str,
                            *, ticket_id: str | None = None) -> list[dict]:
    """Extract decision_refs blocks from markdown/json artifacts.

    Accepts ``Path`` or ``str`` so callers (verify.py, accept scripts) need not
    agree on a single type before the file exists check.
    """
    path = Path(path)
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        try:
            raw = json.loads(text)
        except json.JSONDecodeError:
            return []
        return _from_json(raw, ticket_id=ticket_id, source=str(path))
    return _from_markdown(text, ticket_id=ticket_id, source=str(path))


def collect_change_artifacts(change_dir: Path | str,
                             extra_paths: list[Path | str] | None = None,
                             *, ticket_id: str | None = None) -> list[dict]:
    """Load decision_refs from the standard artifact set (+ optional extras).

    When ``ticket_id`` is set, extras are tagged with that ticket so serial
    ``ticket-accept --artifact`` scopes correctly.
    """
    change = Path(change_dir)
    artifacts: list[dict] = []
    for rel in ARTIFACT_RELS:
        artifacts.extend(load_artifact_decisions(change / rel))
    for path in extra_paths or []:
        artifacts.extend(load_artifact_decisions(path, ticket_id=ticket_id))
    return artifacts


def filter_artifacts_for_ticket(artifacts: list[dict], ticket_id: str) -> list[dict]:
    """Keep only artifacts that belong to ``ticket_id``.

    Change-level shared files without a ticket tag are excluded from single-ticket
    acceptance so an unrelated ticket's bad boundary cannot fail this ticket.
    """
    tid = str(ticket_id)
    return [a for a in artifacts if str(a.get("ticket_id") or "") == tid]


def check_change_consistency(change_dir: Path | str, store_records: list,
                             *, require_boundary: bool = True,
                             extra_paths: list[Path | str] | None = None,
                             ticket_id: str | None = None) -> dict:
    """Run boundary/scope consistency against a change's ticket/acceptance artifacts.

    ``ticket_id`` scopes the scan to that ticket's artifacts (serial accept /
    task-done). Omit it for change-level ``verify.py decision-consistency``.
    """
    artifacts = collect_change_artifacts(
        change_dir, extra_paths=extra_paths, ticket_id=ticket_id)
    if ticket_id is not None:
        artifacts = filter_artifacts_for_ticket(artifacts, ticket_id)
    result = check_consistency(store_records, artifacts,
                               require_boundary=require_boundary)
    result["artifact_count"] = len(artifacts)
    if ticket_id is not None:
        result["ticket_id"] = str(ticket_id)
    return result


def _ticket_id_of(raw: dict, fallback: str | None = None) -> str | None:
    for key in ("ticket_id", "ticket", "task_id"):
        val = raw.get(key)
        if val is not None and str(val).strip():
            return str(val).strip()
    # Ticket row shape: ``{"id": "T-A", "decision_refs": [...]}``. Never treat a
    # decision-ref object's ``id`` (decision id) as a ticket tag.
    if "decision_refs" in raw and raw.get("id") is not None and str(raw.get("id")).strip():
        return str(raw["id"]).strip()
    return fallback


def _from_json(raw: Any, *, ticket_id: str | None = None,
               source: str | None = None) -> list[dict]:
    out = []
    if isinstance(raw, dict):
        here = _ticket_id_of(raw, ticket_id)
        if "decision_refs" in raw:
            for item in _normalize_refs(
                    raw.get("decision_refs"),
                    raw.get("boundary"),
                    raw.get("accepted_scope")):
                if here:
                    item["ticket_id"] = here
                if source:
                    item["source"] = source
                out.append(item)
        for key in ("tickets", "samples", "items", "rows"):
            if isinstance(raw.get(key), list):
                for item in raw[key]:
                    child_tid = here
                    if isinstance(item, dict):
                        child_tid = _ticket_id_of(item, here)
                    out.extend(_from_json(item, ticket_id=child_tid, source=source))
    elif isinstance(raw, list):
        for item in raw:
            out.extend(_from_json(item, ticket_id=ticket_id, source=source))
    return out


_REF_LINE = re.compile(
    r"decision_refs?\s*[:=]\s*`?([A-Za-z0-9_.,\-\s]+)`?", re.I)
_BOUNDARY_JSON = re.compile(r"boundary\s*[:=]\s*(\{.*?\})", re.I | re.S)
_SCOPE_JSON = re.compile(r"accepted_scope\s*[:=]\s*(\{.*?\})", re.I | re.S)
_FENCE_JSON = re.compile(r"```json\s*(\{.*?\})\s*```", re.I | re.S)
_TICKET_LINE = re.compile(
    r"(?:ticket|task)(?:_id)?\s*[:=]\s*`?([A-Za-z0-9_.\-]+)`?", re.I)


def _from_markdown(text: str, *, ticket_id: str | None = None,
                   source: str | None = None) -> list[dict]:
    out = []
    for block in _FENCE_JSON.findall(text):
        try:
            raw = json.loads(block)
        except json.JSONDecodeError:
            continue
        out.extend(_from_json(raw, ticket_id=ticket_id, source=source))
    for m in _REF_LINE.finditer(text):
        ids = [x.strip() for x in re.split(r"[,/\s]+", m.group(1)) if x.strip()]
        boundary = {}
        scope = {}
        # nearest boundary / accepted_scope json after the ref line
        tail = text[m.end(): m.end() + 400]
        bm = _BOUNDARY_JSON.search(tail)
        if bm:
            try:
                boundary = json.loads(bm.group(1))
            except json.JSONDecodeError:
                boundary = {}
        sm = _SCOPE_JSON.search(tail)
        if sm:
            try:
                scope = json.loads(sm.group(1))
            except json.JSONDecodeError:
                scope = {}
        head = text[max(0, m.start() - 200): m.start()]
        tm = _TICKET_LINE.search(head) or _TICKET_LINE.search(tail)
        here = tm.group(1) if tm else ticket_id
        for did in ids:
            item = {"decision_id": did, "boundary": boundary,
                    "accepted_scope": dict(scope)}
            if here:
                item["ticket_id"] = here
            if source:
                item["source"] = source
            out.append(item)
    return out


def _normalize_refs(refs, boundary=None, accepted_scope=None) -> list[dict]:
    out = []
    boundary = boundary if isinstance(boundary, dict) else {}
    top_scope = accepted_scope if isinstance(accepted_scope, dict) else {}
    if isinstance(refs, str):
        refs = [refs]
    if not isinstance(refs, list):
        return out
    for item in refs:
        if isinstance(item, str):
            out.append({
                "decision_id": item,
                "boundary": dict(boundary),
                "accepted_scope": dict(top_scope),
            })
        elif isinstance(item, dict):
            did = item.get("decision_id") or item.get("id") or ""
            b = item.get("boundary") if isinstance(item.get("boundary"), dict) else boundary
            if isinstance(item.get("accepted_scope"), dict):
                scope = item.get("accepted_scope")
            else:
                scope = top_scope
            row = {
                "decision_id": str(did),
                "boundary": dict(b or {}),
                "accepted_scope": dict(scope or {}),
            }
            tid = _ticket_id_of(item)
            if tid:
                row["ticket_id"] = tid
            out.append(row)
    return out


def _has_set(boundary: dict) -> bool:
    return any(k in boundary for k in _SET_KEYS)


def _has_recognized_boundary(boundary: dict) -> bool:
    return any(k in boundary for k in (*_NUMERIC_KEYS, *_SET_KEYS))


def _set_values(boundary: dict) -> set:
    if "members" in boundary:
        raw = boundary.get("members")
    else:
        raw = boundary.get("set")
    if raw is None:
        return set()
    return {str(x) for x in raw}


def _boundary_selectively_inherited(expected: dict, actual: dict) -> bool:
    """True when artifact declares recognized boundary dims the decision also has.

    Unrelated numeric keys on a scope-only decision do *not* count — that is
    anti-omission dodge, not 「本票未承接」.
    """
    if not _has_recognized_boundary(actual):
        return False
    if any(k in actual and k in expected for k in _NUMERIC_KEYS):
        return True
    if _has_set(actual) and _has_set(expected):
        return True
    return False


def compare_boundaries(expected: dict, actual: dict) -> list[str]:
    """Return conflict messages; empty means compatible.

    Distinguishes:
      * missing set field (key absent while this ticket inherits set)
      * explicit empty set ``members: []`` vs non-empty decision
      * member set drift

    Selective inheritance: if the artifact declares recognized boundary keys,
    only those dimension families are checked. If it declares none (e.g.
    ``boundary={}``), all dimensions present on the decision are required —
    ID-only inheritance of a set decision is a missing-set failure.
    """
    problems = []
    if not expected and not actual:
        return problems

    recognized = _has_recognized_boundary(actual)
    check_numeric = (
        any(k in actual for k in _NUMERIC_KEYS) if recognized
        else any(k in expected for k in _NUMERIC_KEYS))
    check_set = _has_set(actual) if recognized else _has_set(expected)

    if check_numeric:
        for key in _NUMERIC_KEYS:
            if key not in expected:
                continue
            if key in actual:
                if expected[key] != actual[key]:
                    problems.append(
                        f"{key}: expected {expected[key]!r} vs artifact {actual[key]!r}")
            else:
                problems.append(
                    f"{key}: missing in artifact (expected {expected[key]!r})")

    if check_set:
        if not _has_set(actual):
            problems.append(
                f"members: missing in artifact "
                f"(expected {sorted(_set_values(expected))!r})")
        elif _has_set(expected):
            exp = _set_values(expected)
            act = _set_values(actual)
            if exp != act:
                added = sorted(act - exp)
                removed = sorted(exp - act)
                problems.append(
                    f"set members drifted: added={added} removed={removed}")
        # actual claims a set while decision has none → no conflict (superset-ish)
    return problems


def compare_accepted_scopes(expected: dict, actual: dict) -> list[str]:
    """Return scope conflict messages; empty means compatible.

    Selective inheritance: when ``actual`` declares keys, only those keys are
    checked (值冲突 if values differ; unknown key on artifact is also a conflict).
    When ``actual`` is empty, caller decides whether to require all expected
    keys (必需字段缺失) or skip (本票未承接).
    """
    problems = []
    if not expected and not actual:
        return problems
    if actual:
        for key, act_val in actual.items():
            if key not in expected:
                problems.append(
                    f"accepted_scope.{key}: artifact {act_val!r} "
                    f"but decision has no such key")
                continue
            if expected[key] != act_val:
                problems.append(
                    f"accepted_scope.{key}: expected {expected[key]!r} "
                    f"vs artifact {act_val!r}")
        return problems
    for key, exp_val in expected.items():
        problems.append(
            f"accepted_scope.{key}: missing in artifact (expected {exp_val!r})")
    return problems


def _problem_prefix(did: str, art: dict) -> str:
    src = art.get("ticket_id") or art.get("source")
    if src:
        return f"{did} (ticket/artifact={src})"
    return did


def check_consistency(store_records: list, artifacts: list[dict],
                      *, require_boundary: bool = True) -> dict:
    """Compare artifact decision_refs (+boundaries + accepted_scope) to effective.

    Returns ``{"ok": bool, "problems": [...], "checked": N}``.

    Error classes:
      * 值冲突 — declared accepted_scope / boundary key disagrees with ledger
      * 必需字段缺失 — decision has constraints the ticket must inherit but
        ticket omitted them (including anti-omission: empty scope + unrelated
        boundary on a scope-only decision)
      * 本票未承接 — ticket selectively inherits other dims only; scope keys
        on the decision are not required for that ticket
    """
    effective = latest_effective_decisions(store_records)
    by_id = {v["decision_id"]: v for v in effective.values()}
    # Also index unresolved/invalidated for readability of errors
    all_by_id = {}
    for r in store_records:
        all_by_id[getattr(r, "decision_id", "")] = r

    problems = []
    checked = 0
    for art in artifacts:
        did = art.get("decision_id") or ""
        if not did:
            continue
        checked += 1
        rec = by_id.get(did)
        if rec is None:
            raw = all_by_id.get(did)
            if raw is not None and getattr(raw, "status", "") not in APPROVED_STATUSES | {"APPLIED"}:
                problems.append(
                    f"{did}: referenced but not an effective (approved) decision "
                    f"(status={getattr(raw, 'status', '')})")
            else:
                problems.append(f"{did}: decision_ref not found in effective decisions")
            continue
        exp_b = rec.get("boundary") or {}
        act_b = art.get("boundary") or {}
        exp_s = rec.get("accepted_scope") or {}
        act_s = art.get("accepted_scope") or {}
        prefix = _problem_prefix(did, art)

        has_recog_b = _has_recognized_boundary(act_b)
        has_scope_decl = bool(act_s)

        if require_boundary and not exp_b and not exp_s and not has_recog_b and not has_scope_decl:
            problems.append(
                f"{prefix}: ID match only — no boundary/accepted_scope on "
                "decision or artifact (forbidden to claim consistency by ID alone)")
            continue

        for msg in compare_boundaries(exp_b, act_b):
            problems.append(f"{prefix}: {msg}")

        # Scope: selective when artifact declares keys; otherwise require all
        # unless the ticket selectively inherits real boundary dims from this
        # decision (本票未承接 scope).
        if act_s:
            for msg in compare_accepted_scopes(exp_s, act_s):
                problems.append(f"{prefix}: {msg}")
        elif exp_s and not _boundary_selectively_inherited(exp_b, act_b):
            for msg in compare_accepted_scopes(exp_s, {}):
                problems.append(f"{prefix}: {msg}")
        # else: 本票未承接 accepted_scope — skip

    return {"ok": not problems, "problems": problems, "checked": checked,
            "effective_count": len(by_id)}
