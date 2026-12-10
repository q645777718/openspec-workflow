"""Acceptance coverage closure: confirm criteria × evidence before \"done\".

Loads user-confirmed acceptance criteria (Validation Matrix rows and/or an
explicit machine ledger), evaluates each against recorded evidence, and
emits idempotent gap-rework tickets for only what still needs work.

Status vocabulary (reuse existing meanings):
  pass            — evidence proves the criterion
  fail            — evidence proves the criterion failed
  not_evaluated   — missing / insufficient / wrong-entry evidence
  na              — approved not-applicable (must carry rationale)

Does not invent new hard gates from model suggestions; does not drop
confirmed criteria when evidence rows are deleted.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

STORE_REL = Path(".flow") / "acceptance-closure.json"
CRITERIA_REL = Path(".flow") / "acceptance-criteria.json"
EVIDENCE_REL = Path(".flow") / "acceptance-evidence.json"
REWORK_REL = Path(".flow") / "acceptance-rework.json"
MATRIX_HEAD = re.compile(r"^## Validation Matrix$", re.M)
DOD_HEAD = re.compile(r"^## Definition of Done$", re.M)

STATUS_PASS = "pass"
STATUS_FAIL = "fail"
STATUS_NE = "not_evaluated"
STATUS_NA = "na"
STATUSES = (STATUS_PASS, STATUS_FAIL, STATUS_NE, STATUS_NA)

ENTRY_CLI = "cli"
ENTRY_LIBRARY = "library"
ENTRY_REVIEW = "review"
ENTRY_ANY = "any"

GAP_REVERIFY = "reverify"
GAP_FIX = "fix"
GAP_CLARIFY = "clarify"


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _canon(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _read_json(path: Path) -> Any:
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def parse_validation_matrix(spec_text: str, *, source: str) -> list[dict]:
    """Parse Validation Matrix rows into criterion dicts (compatible read)."""
    m = MATRIX_HEAD.search(spec_text)
    if not m:
        return []
    d = DOD_HEAD.search(spec_text)
    section = spec_text[m.end(): d.start() if d else len(spec_text)]
    out: list[dict] = []
    for line in section.splitlines():
        if not line.startswith("|") or re.match(r"^\|\s*[-:|\s]+\|$", line):
            continue
        if "验证项 ID" in line or "验证项ID" in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        vid, scenario, expect, method, evidence = cells[:5]
        grade = cells[5].strip("`") if len(cells) > 5 else "fatal"
        if not vid or vid.lower() in ("id", "验证项 id"):
            continue
        required = grade != "advisory"
        entry = ENTRY_ANY
        method_l = method.lower()
        if "cli" in method_l or "命令" in method or "正式入口" in method:
            entry = ENTRY_CLI
        elif "库" in method or "library" in method_l or "unit" in method_l:
            entry = ENTRY_LIBRARY
        elif "review" in method_l or "评审" in method:
            entry = ENTRY_REVIEW
        expects: dict[str, Any] = {"outcome": "pass", "assertions": []}
        if any(k in expect for k in ("拒绝", "冲突", "reject", "负例")):
            expects["outcome"] = "reject_boundary"
        if "连续" in expect or "成功链" in expect or "chain" in expect.lower():
            expects["chain"] = True
        out.append({
            "id": vid,
            "text": f"{scenario} → {expect}",
            "source": f"{source}#{vid}",
            "source_excerpt": line.strip(),
            "required": required,
            "entry": entry,
            "expects": expects,
            "method": method,
            "evidence_hint": evidence,
            "grade": grade,
            "na_reason": None,
            "depends_on": [],
        })
    return out


def load_matrix_criteria(change_dir: Path | str) -> list[dict]:
    change = Path(change_dir)
    specs = change / "specs"
    rows: list[dict] = []
    if specs.is_dir():
        for path in sorted(specs.rglob("spec.md")):
            rel = str(path.relative_to(change))
            rows.extend(parse_validation_matrix(
                path.read_text(encoding="utf-8"), source=rel))
    return rows


def load_explicit_criteria(change_dir: Path | str) -> list[dict]:
    """Machine ledger (fixtures / overlays). Does not replace matrix rows."""
    raw = _read_json(Path(change_dir) / CRITERIA_REL)
    if raw is None:
        return []
    items = raw if isinstance(raw, list) else raw.get("criteria") or []
    out = []
    for item in items:
        cid = str(item.get("id") or "").strip()
        if not cid:
            continue
        out.append({
            "id": cid,
            "text": item.get("text") or item.get("statement") or cid,
            "source": item.get("source") or str(CRITERIA_REL),
            "source_excerpt": item.get("source_excerpt") or item.get("text") or "",
            "required": bool(item.get("required", True)),
            "entry": item.get("entry") or ENTRY_ANY,
            "expects": dict(item.get("expects") or {"outcome": "pass"}),
            "method": item.get("method") or "",
            "evidence_hint": item.get("evidence_hint") or "",
            "grade": item.get("grade") or ("fatal" if item.get("required", True) else "advisory"),
            "na_reason": item.get("na_reason"),
            "depends_on": list(item.get("depends_on") or []),
        })
    return out


def merge_criteria(matrix: list[dict], explicit: list[dict]) -> list[dict]:
    """Union by id; explicit may enrich/override machine fields, never drop ids."""
    by_id: dict[str, dict] = {}
    for row in matrix:
        by_id[row["id"]] = dict(row)
    for row in explicit:
        cur = by_id.get(row["id"])
        if cur is None:
            by_id[row["id"]] = dict(row)
            continue
        merged = dict(cur)
        for key in ("text", "source", "source_excerpt", "entry", "method",
                    "evidence_hint", "grade", "na_reason"):
            if row.get(key) not in (None, ""):
                merged[key] = row[key]
        if row.get("expects"):
            expects = dict(merged.get("expects") or {})
            expects.update(row["expects"])
            merged["expects"] = expects
        if "required" in row:
            merged["required"] = bool(row["required"])
        deps = list(merged.get("depends_on") or [])
        for d in row.get("depends_on") or []:
            if d not in deps:
                deps.append(d)
        merged["depends_on"] = deps
        by_id[row["id"]] = merged
    return [by_id[k] for k in sorted(by_id)]


def load_criteria(change_dir: Path | str) -> list[dict]:
    return merge_criteria(load_matrix_criteria(change_dir),
                          load_explicit_criteria(change_dir))


def load_evidence(change_dir: Path | str) -> list[dict]:
    raw = _read_json(Path(change_dir) / EVIDENCE_REL)
    if raw is None:
        return []
    items = raw if isinstance(raw, list) else raw.get("evidence") or []
    out = []
    for item in items:
        if not item.get("criterion_id"):
            continue
        out.append(dict(item))
    return out


def load_rework(change_dir: Path | str) -> dict:
    raw = _read_json(Path(change_dir) / REWORK_REL)
    if not isinstance(raw, dict):
        return {"tickets": [], "history": []}
    raw.setdefault("tickets", [])
    raw.setdefault("history", [])
    return raw


def save_evidence(change_dir: Path | str, evidence: list[dict]) -> None:
    _write_json(Path(change_dir) / EVIDENCE_REL, {"evidence": evidence})


def save_criteria(change_dir: Path | str, criteria: list[dict]) -> None:
    _write_json(Path(change_dir) / CRITERIA_REL, {"criteria": criteria})


def save_rework(change_dir: Path | str, store: dict) -> None:
    _write_json(Path(change_dir) / REWORK_REL, store)


def _evidence_for(criterion_id: str, evidence: list[dict]) -> list[dict]:
    return [e for e in evidence if e.get("criterion_id") == criterion_id]


def _assertions_ok(expects: dict, ev: dict) -> bool:
    needed = list(expects.get("assertions") or [])
    if not needed:
        return True
    found = set(ev.get("assertions_found") or [])
    # Also allow scanning a shared log text for each assertion token.
    log = str(ev.get("log") or ev.get("stdout") or "")
    for a in needed:
        if a in found or a in log:
            continue
        return False
    return True


def _chain_ok(expects: dict, ev: dict) -> tuple[bool, str]:
    if not expects.get("chain"):
        return True, ""
    chain = ev.get("chain") or {}
    required_keys = ("change", "decision_id", "ticket")
    missing = [k for k in required_keys if not chain.get(k)]
    if missing:
        return False, f"chain missing {missing}"
    if not chain.get("complete"):
        return False, "chain incomplete (dispatch/result not both proven on same ids)"
    if ev.get("fragmented"):
        return False, "fragmented runs cannot prove continuous path"
    return True, ""


def _entry_ok(need: str, ev: dict) -> tuple[bool, str]:
    got = ev.get("entry") or ENTRY_ANY
    if need in (None, "", ENTRY_ANY):
        return True, ""
    if got == need:
        return True, ""
    if need == ENTRY_CLI and got == ENTRY_LIBRARY:
        return False, "entry_mismatch: library evidence cannot satisfy formal CLI"
    if need == ENTRY_LIBRARY and got == ENTRY_CLI:
        return True, ""  # CLI is stronger than library for library-level claims
    if need == ENTRY_REVIEW and got != ENTRY_REVIEW:
        return False, f"entry_mismatch: need review, got {got}"
    return False, f"entry_mismatch: need {need}, got {got}"


def _reject_boundary_ok(expects: dict, ev: dict) -> tuple[str, str]:
    """Return (status, reason) for negative boundary criteria."""
    rc = ev.get("rc")
    conflict = ev.get("conflict_code") or ev.get("conflict")
    want = expects.get("conflict_code")
    crash = bool(ev.get("crash") or ev.get("config_error")
                 or ev.get("failure_class") in ("crash", "config", "env"))
    if crash:
        return STATUS_FAIL, "non-boundary failure (crash/config/env) ≠ boundary reject"
    if rc in (0, "0", None) and not conflict:
        return STATUS_FAIL, "expected boundary reject but command succeeded"
    if want:
        if conflict == want:
            return STATUS_PASS, "boundary conflict matched"
        if conflict:
            return STATUS_FAIL, f"conflict {conflict!r} ≠ required {want!r}"
        # rc != 0 alone is insufficient
        return STATUS_NE, "rc!=0 without identifiable boundary conflict"
    if conflict:
        return STATUS_PASS, "boundary conflict identified"
    if rc not in (0, "0", None):
        return STATUS_NE, "rc!=0 alone cannot prove boundary reject"
    return STATUS_FAIL, "no boundary reject evidence"


def evaluate_criterion(criterion: dict, evidence: list[dict],
                       *, live_fps: dict[str, str] | None = None) -> dict:
    cid = criterion["id"]
    if criterion.get("na_reason"):
        return {
            "id": cid,
            "status": STATUS_NA,
            "reason": f"approved N/A: {criterion['na_reason']}",
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [],
        }

    rows = _evidence_for(cid, evidence)
    if not rows:
        return {
            "id": cid,
            "status": STATUS_NE,
            "reason": "missing evidence",
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [],
        }

    # Prefer newest matching row.
    ev = rows[-1]
    expects = dict(criterion.get("expects") or {})
    need_entry = criterion.get("entry") or ENTRY_ANY

    # Stale: depends_on fingerprints drifted since evidence was recorded.
    live_fps = live_fps or {}
    stale = []
    recorded = dict(ev.get("fingerprints") or {})
    for dep in criterion.get("depends_on") or []:
        if dep in live_fps and dep in recorded and live_fps[dep] != recorded[dep]:
            stale.append(dep)
        elif dep in live_fps and dep not in recorded:
            stale.append(dep)
    if stale:
        return {
            "id": cid,
            "status": STATUS_NE,
            "reason": f"stale evidence; deps changed: {stale}",
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [ev.get("id") or ev.get("path") or "evidence"],
            "gap": GAP_REVERIFY,
        }

    ok_entry, entry_reason = _entry_ok(need_entry, ev)
    if not ok_entry:
        return {
            "id": cid,
            "status": STATUS_NE,
            "reason": entry_reason,
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [ev.get("id") or "evidence"],
            "gap": GAP_REVERIFY,
        }

    if expects.get("outcome") == "reject_boundary":
        status, reason = _reject_boundary_ok(expects, ev)
        gap = None
        if status == STATUS_NE:
            gap = GAP_REVERIFY
        elif status == STATUS_FAIL:
            gap = GAP_FIX
        return {
            "id": cid,
            "status": status,
            "reason": reason,
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [ev.get("id") or "evidence"],
            "gap": gap,
        }

    ok_chain, chain_reason = _chain_ok(expects, ev)
    if not ok_chain:
        return {
            "id": cid,
            "status": STATUS_NE,
            "reason": chain_reason,
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [ev.get("id") or "evidence"],
            "gap": GAP_REVERIFY,
        }

    if not _assertions_ok(expects, ev):
        return {
            "id": cid,
            "status": STATUS_NE,
            "reason": "required assertions not found in evidence/log",
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [ev.get("id") or "evidence"],
            "gap": GAP_REVERIFY,
        }

    if ev.get("declared_fail"):
        return {
            "id": cid,
            "status": STATUS_FAIL,
            "reason": ev.get("fail_reason") or "evidence declares failure",
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": [ev.get("id") or "evidence"],
            "gap": GAP_FIX,
        }

    outcome = expects.get("outcome", "pass")
    if outcome == "pass":
        rc = ev.get("rc")
        if rc not in (0, "0", None) and need_entry == ENTRY_CLI:
            return {
                "id": cid,
                "status": STATUS_FAIL,
                "reason": f"formal entry rc={rc} (success path required)",
                "required": bool(criterion.get("required", True)),
                "text": criterion.get("text"),
                "source": criterion.get("source"),
                "evidence_refs": [ev.get("id") or "evidence"],
                "gap": GAP_FIX,
            }
        if ev.get("result") == "CANDIDATE" and expects.get("require_success_result"):
            return {
                "id": cid,
                "status": STATUS_NE,
                "reason": "CANDIDATE/helper output ≠ successful dispatch result",
                "required": bool(criterion.get("required", True)),
                "text": criterion.get("text"),
                "source": criterion.get("source"),
                "evidence_refs": [ev.get("id") or "evidence"],
                "gap": GAP_REVERIFY,
            }

    return {
        "id": cid,
        "status": STATUS_PASS,
        "reason": "evidence satisfies criterion",
        "required": bool(criterion.get("required", True)),
        "text": criterion.get("text"),
        "source": criterion.get("source"),
        "evidence_refs": [ev.get("id") or "evidence"],
        "gap": None,
    }


def evaluate(change_dir: Path | str,
             *, live_fps: dict[str, str] | None = None,
             criteria: list[dict] | None = None,
             evidence: list[dict] | None = None) -> dict:
    change = Path(change_dir)
    criteria = criteria if criteria is not None else load_criteria(change)
    evidence = evidence if evidence is not None else load_evidence(change)
    live_fps = live_fps if live_fps is not None else load_live_fingerprints(change)

    rows = [evaluate_criterion(c, evidence, live_fps=live_fps) for c in criteria]
    # Denominator integrity: criteria list is authoritative; deleting evidence
    # cannot remove a criterion from the report.
    summary = {
        "pass": sum(1 for r in rows if r["status"] == STATUS_PASS),
        "fail": sum(1 for r in rows if r["status"] == STATUS_FAIL),
        "not_evaluated": sum(1 for r in rows if r["status"] == STATUS_NE),
        "na": sum(1 for r in rows if r["status"] == STATUS_NA),
        "total": len(rows),
        "required_total": sum(1 for r in rows if r.get("required")),
    }
    blockers = [
        r for r in rows
        if r.get("required") and r["status"] in (STATUS_FAIL, STATUS_NE)
    ]
    overall = STATUS_PASS if not blockers else (
        STATUS_FAIL if any(r["status"] == STATUS_FAIL for r in blockers)
        else STATUS_NE
    )
    return {
        "change": change.name,
        "overall": overall,
        "summary": summary,
        "rows": rows,
        "blockers": [r["id"] for r in blockers],
        "generated_at": _now(),
    }


def load_live_fingerprints(change_dir: Path | str) -> dict[str, str]:
    """Optional live fingerprint map from .flow/acceptance-fingerprints.json."""
    raw = _read_json(Path(change_dir) / ".flow" / "acceptance-fingerprints.json")
    if isinstance(raw, dict):
        return {str(k): str(v) for k, v in raw.items()}
    return {}


def save_live_fingerprints(change_dir: Path | str, fps: dict[str, str]) -> None:
    _write_json(Path(change_dir) / ".flow" / "acceptance-fingerprints.json", fps)


def gap_ticket_id(criterion_id: str, gap_kind: str) -> str:
    return f"ACC-{gap_kind.upper()}-{criterion_id}"


def dispatch_gaps(evaluation: dict, change_dir: Path | str | None = None) -> dict:
    """Create/update rework tickets only for gaps; idempotent by ticket id.

    Returns materials for the next dispatch: only gap criteria, not full context
    of already-passing items.
    """
    store = load_rework(change_dir) if change_dir else {"tickets": [], "history": []}
    existing = {t["id"]: t for t in store.get("tickets") or []}
    created = []
    materials = []
    for row in evaluation.get("rows") or []:
        if row["status"] in (STATUS_PASS, STATUS_NA):
            # Close any open ticket for this criterion.
            for tid, ticket in list(existing.items()):
                if ticket.get("criterion_id") == row["id"] and ticket.get("status") == "open":
                    ticket["status"] = "closed"
                    ticket["closed_at"] = _now()
                    ticket["close_reason"] = f"criterion now {row['status']}"
            continue
        gap = row.get("gap") or (
            GAP_FIX if row["status"] == STATUS_FAIL else GAP_REVERIFY
        )
        if row["status"] == STATUS_NE and "boundary" in (row.get("reason") or "").lower():
            # Insufficient proof of reject → reverify; implementation wrong → fix already set.
            pass
        tid = gap_ticket_id(row["id"], gap)
        payload = {
            "id": tid,
            "criterion_id": row["id"],
            "gap": gap,
            "status": "open",
            "reason": row.get("reason"),
            "text": row.get("text"),
            "source": row.get("source"),
            "materials": {
                "criterion_id": row["id"],
                "source": row.get("source"),
                "reason": row.get("reason"),
                # Explicitly omit passing siblings' full context.
                "include_passing_context": False,
            },
        }
        materials.append(payload["materials"])
        if tid in existing and existing[tid].get("status") == "open":
            # Idempotent: refresh reason, do not duplicate.
            existing[tid]["reason"] = payload["reason"]
            existing[tid]["materials"] = payload["materials"]
            existing[tid]["updated_at"] = _now()
            continue
        if tid in existing and existing[tid].get("status") == "closed":
            # Re-open if the criterion regressed.
            existing[tid] = {**payload, "reopened_at": _now(),
                             "prior_closed_at": existing[tid].get("closed_at")}
            created.append(tid)
            continue
        existing[tid] = {**payload, "created_at": _now()}
        created.append(tid)

    store["tickets"] = list(existing.values())
    store["history"] = list(store.get("history") or [])
    store["history"].append({
        "at": _now(),
        "overall": evaluation.get("overall"),
        "created": created,
        "open_count": sum(1 for t in store["tickets"] if t.get("status") == "open"),
    })
    if change_dir is not None:
        save_rework(change_dir, store)
    open_tickets = [t for t in store["tickets"] if t.get("status") == "open"]
    return {
        "created": created,
        "open_tickets": open_tickets,
        "materials": materials,
        "open_count": len(open_tickets),
    }


def short_report(evaluation: dict, gaps: dict | None = None) -> str:
    """Daily short output: overall, failing/missing standards, next action."""
    lines = [
        f"acceptance-closure: overall={evaluation['overall']}",
        (
            f"summary pass={evaluation['summary']['pass']} "
            f"fail={evaluation['summary']['fail']} "
            f"not_evaluated={evaluation['summary']['not_evaluated']} "
            f"na={evaluation['summary']['na']} "
            f"total={evaluation['summary']['total']}"
        ),
    ]
    blockers = [
        r for r in evaluation.get("rows") or []
        if r["id"] in set(evaluation.get("blockers") or [])
    ]
    if blockers:
        lines.append("blockers:")
        for r in blockers:
            lines.append(f"  - {r['id']}: {r['status']} — {r.get('reason')}")
    else:
        lines.append("blockers: (none)")
    if gaps is not None:
        lines.append(f"rework_open={gaps.get('open_count', 0)}")
        if gaps.get("created"):
            lines.append("rework_created=" + ",".join(gaps["created"]))
        elif gaps.get("open_tickets"):
            lines.append(
                "rework_existing="
                + ",".join(t["id"] for t in gaps["open_tickets"])
            )
    if evaluation["overall"] == STATUS_PASS:
        lines.append("next: proceed (all required criteria satisfied)")
    elif gaps and gaps.get("open_tickets"):
        kinds = sorted({t.get("gap") for t in gaps["open_tickets"]})
        lines.append(
            "next: dispatch gap tickets only ("
            + ",".join(k for k in kinds if k)
            + ")"
        )
    else:
        lines.append("next: record evidence or fix failures for blockers")
    return "\n".join(lines)


def run_closure(change_dir: Path | str, *, persist: bool = True) -> dict:
    """Evaluate + dispatch gaps; persist matrix snapshot under .flow/."""
    change = Path(change_dir)
    evaluation = evaluate(change)
    gaps = dispatch_gaps(evaluation, change if persist else None)
    report = {
        "evaluation": evaluation,
        "gaps": {
            "created": gaps["created"],
            "open_count": gaps["open_count"],
            "open_tickets": gaps["open_tickets"],
            "materials": gaps["materials"],
        },
        "short": short_report(evaluation, gaps),
    }
    if persist:
        _write_json(change / STORE_REL, {
            "version": 1,
            "generated_at": _now(),
            "overall": evaluation["overall"],
            "summary": evaluation["summary"],
            "rows": evaluation["rows"],
            "blockers": evaluation["blockers"],
            "rework_open": gaps["open_count"],
        })
    return report


def overall_blocks_done(evaluation: dict) -> bool:
    """True when formal completion must not claim all-pass."""
    return evaluation.get("overall") != STATUS_PASS
