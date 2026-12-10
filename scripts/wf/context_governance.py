"""Expert-level context inheritance, handoff and isolation governance.

Four strategies:
  ARTIFACT_ONLY     cross-expert default: structured artifacts/decisions/basis/
                    constraints/dependencies/acceptance/risks; never chat history.
  SESSION_RESUME    same (task, owner) retry/resume; requires matching task
                    version, input hash, gate hash and owner; carries that
                    session's messages only.
  SELECTIVE_CONTEXT caller selects sources; everything else is denied.
  FRESH_CONTEXT     Phase 2/4 and independent reviews: no inherited session,
                    no implementer notes, no other reviewer drafts.

Isolation is enforced by this controller-side assembler (source allow-lists,
completeness checks, contamination scanning, budget checks) plus the worker's
tool manifest and no-host-context design; it is not prompt-only.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import context as CTX
from . import session as SESSION
from .audit import sha256_text
from .errors import NotEvaluated, Rejected
from .policy import MAX_FILE, read_file

STRATEGIES = ("ARTIFACT_ONLY", "SESSION_RESUME", "SELECTIVE_CONTEXT", "FRESH_CONTEXT")
POLICY_FILE = "templates/context-governance.json"
HANDOFF_FIELDS = ("artifacts", "decisions", "decision_basis", "constraints",
                  "dependencies", "acceptance", "risks")


def load_policy(root: Path, change: Path | None = None) -> dict:
    base = root / POLICY_FILE
    if not base.is_file():
        raise NotEvaluated(f"context governance policy missing: {base}")
    frozen = json.loads(base.read_text(encoding="utf-8"))
    policy = frozen
    if change is not None:
        override = Path(change) / "context-governance.json"
        if override.is_file():
            policy = _merge(policy, json.loads(override.read_text(encoding="utf-8")))
    # Mandatory isolation is frozen: a change policy may add phases/roles but
    # cannot remove them.
    frozen_fresh = frozen.get("fresh_context", {}) or {}
    merged_fresh = dict(policy.get("fresh_context", {}) or {})
    merged_fresh["phases"] = sorted(
        {str(p) for p in (frozen_fresh.get("phases", []) or [])}
        | {str(p) for p in (merged_fresh.get("phases", []) or [])})
    merged_fresh["roles"] = sorted(
        set(frozen_fresh.get("roles", []) or []) | set(merged_fresh.get("roles", []) or []))
    policy = dict(policy)
    policy["fresh_context"] = merged_fresh
    return policy


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def strategy_for(phase: int | str, role: str, task: dict, policy: dict, *,
                 explicit: str | None = None, retry: bool = False,
                 has_session: bool = False) -> str:
    fresh = policy.get("fresh_context", {})
    mandatory = (str(phase) in {str(p) for p in fresh.get("phases", [])}
                 or role in fresh.get("roles", []))
    if mandatory:
        # Frozen safety constraint: mandatory isolation outranks any task or CLI choice.
        if explicit and explicit != "FRESH_CONTEXT":
            raise Rejected(
                f"explicit context strategy {explicit!r} cannot override mandatory "
                f"FRESH_CONTEXT isolation for phase {phase} / role {role!r}")
        declared = task.get("context_strategy")
        if declared and declared != "FRESH_CONTEXT":
            raise Rejected(
                f"task context_strategy {declared!r} cannot override mandatory "
                f"FRESH_CONTEXT isolation for phase {phase} / role {role!r}")
        return "FRESH_CONTEXT"
    if explicit:
        if explicit not in STRATEGIES:
            raise Rejected(f"unknown context strategy: {explicit!r}")
        return explicit
    declared = task.get("context_strategy")
    if declared:
        if declared not in STRATEGIES:
            raise Rejected(f"unknown task context_strategy: {declared!r}")
        return declared
    if retry and has_session:
        return "SESSION_RESUME"
    return policy.get("default_strategy", "ARTIFACT_ONLY")


def _nonempty(value) -> bool:
    return isinstance(value, str) and len(value.strip()) >= 8


def validate_handoff(bundle: dict, policy: dict, *, required: bool = True) -> list[str]:
    problems = []
    hcfg = policy.get("handoff", {})
    for field in hcfg.get("required", HANDOFF_FIELDS):
        if field not in bundle:
            problems.append(f"handoff missing {field}")
    if not required and problems:
        return []
    if not isinstance(bundle.get("artifacts"), list):
        problems.append("handoff.artifacts must be a list")
    if not isinstance(bundle.get("constraints"), list) or not all(
            _nonempty(c) for c in bundle.get("constraints", [])):
        problems.append("handoff.constraints must be non-empty strings")
    if not isinstance(bundle.get("acceptance"), list) or not all(
            _nonempty(a) for a in bundle.get("acceptance", [])):
        problems.append("handoff.acceptance must be non-empty strings")
    if not isinstance(bundle.get("dependencies"), list):
        problems.append("handoff.dependencies must be a list")
    def present(value) -> bool:
        return isinstance(value, str) and len(value.strip()) >= 1

    decisions = bundle.get("decisions")
    if not isinstance(decisions, list):
        problems.append("handoff.decisions must be a list")
    else:
        for index, decision in enumerate(decisions):
            if not isinstance(decision, dict):
                problems.append(f"handoff.decisions[{index}] must be an object")
                continue
            for field in hcfg.get("decision_required", []):
                value = decision.get(field)
                ok = present(value) if field in ("id", "status") else _nonempty(value)
                if not ok:
                    problems.append(f"handoff.decisions[{index}].{field} missing/too short")
    if not isinstance(bundle.get("decision_basis"), list) or not all(
            _nonempty(b) for b in bundle.get("decision_basis", [])):
        problems.append("handoff.decision_basis must be non-empty strings")
    if required and not bundle.get("decisions"):
        problems.append("handoff.decisions is empty")
    if required and not bundle.get("decision_basis"):
        problems.append("handoff.decision_basis is empty")
    risks = bundle.get("risks")
    if not isinstance(risks, list):
        problems.append("handoff.risks must be a list")
    else:
        for index, risk in enumerate(risks):
            if not isinstance(risk, dict):
                problems.append(f"handoff.risks[{index}] must be an object")
                continue
            for field in hcfg.get("risk_required", []):
                value = risk.get(field)
                ok = present(value) if field == "id" else _nonempty(value)
                if not ok:
                    problems.append(f"handoff.risks[{index}].{field} missing/too short")
    return problems


def extract_handoff(graph: dict | None, task: dict) -> dict:
    """Merge structured handoffs from direct dependencies (never chat history)."""
    bundle = {field: [] for field in HANDOFF_FIELDS}
    if not graph:
        return bundle
    by_id = {t.get("task_id"): t for t in graph.get("tasks", [])}
    for dep_id in task.get("depends_on", []):
        dep = by_id.get(dep_id)
        if not dep:
            continue
        handoff = dep.get("handoff") or {}
        ctx = handoff.get("context") or {}
        for field in HANDOFF_FIELDS:
            value = ctx.get(field)
            if isinstance(value, list):
                bundle[field].extend(value)
        for field in ("research",):
            if isinstance(ctx.get(field), list):
                bundle.setdefault(field, []).extend(ctx[field])
        if handoff.get("open_items"):
            bundle.setdefault("open_items", []).extend(handoff["open_items"])
        if handoff.get("blockers"):
            bundle.setdefault("blockers", []).extend(handoff["blockers"])
    return bundle


def _read_tree(base: Path, suffix: str = ".md") -> dict[str, str]:
    out = {}
    if not base.is_dir():
        return out
    for path in sorted(base.rglob(f"*{suffix}")):
        if path.is_file() and not path.is_symlink():
            raw = path.read_bytes()
            if len(raw) <= MAX_FILE:
                out[path.relative_to(base).as_posix()] = raw.decode("utf-8", "replace")
    return out


def _role_permissions(policy: dict, role: str) -> dict:
    perms = policy.get("permissions", {})
    return perms.get("roles", {}).get(role) or perms.get("default", {})


def _contamination(text: str, policy: dict) -> list[str]:
    markers = policy.get("fresh_context", {}).get("forbidden_markers", [])
    low = text.lower()
    return [marker for marker in markers if marker.lower() in low]


def _estimate_tokens(text: str, policy: dict) -> int:
    per = max(1, int(policy.get("budgets", {}).get("chars_per_token", 4)))
    return max(1, len(text.encode("utf-8")) // per)


def assemble(change: Path, root: Path, *, phase: int | str, task: dict,
             graph: dict | None = None, strategy: str | None = None,
             target: Path | None = None, codegraph_query: str | None = None,
             token_budget: int | None = None, session_record: dict | None = None,
             retry: bool = False, diff_text: str | None = None,
             selected_sources: list[str] | None = None,
             max_chars: int = 480_000) -> dict:
    change = Path(change)
    policy = load_policy(root, change)
    role = task.get("owner", "")
    role_perms = _role_permissions(policy, role)
    allowed = set(role_perms.get("allowed", []))
    forbidden = set(role_perms.get("forbidden", []))

    has_session = bool(session_record)
    resolved = strategy_for(phase, role, task,
                            policy, explicit=strategy, retry=retry, has_session=has_session)

    # 1) Build candidate sources. Nothing is included unless the role allows it.
    sources: dict[str, dict] = {}

    def put(name: str, text: str, *, version: str = "", required: bool = False) -> None:
        sources[name] = {"text": text, "sha256": sha256_text(text),
                         "bytes": len(text.encode()), "version": version,
                         "required": required}

    rules = change / ".flow" / f"rules-phase-{phase}.md"
    if not rules.is_file():
        raise NotEvaluated(f"rule pack for phase {phase} not loaded; run flow_gate start/phase first")
    put("rules", rules.read_text(encoding="utf-8"), required=True)
    put("role", CTX._role_text(root, role), required=True)

    # Action-conditioned inject slots (from load-phase-*.json) fold into task_contract
    # so role allow-lists need not declare a new source name.
    load_meta_path = change / ".flow" / f"load-phase-{phase}.json"
    action = "implement"
    inject_keys: list[str] = []
    if load_meta_path.is_file():
        try:
            meta = json.loads(load_meta_path.read_text(encoding="utf-8"))
            action = str(meta.get("action") or action)
            inject_keys = list(meta.get("inject") or [])
        except (json.JSONDecodeError, OSError):
            pass
    diagnosis = task.get("diagnosis") if isinstance(task.get("diagnosis"), dict) else {}
    inject_payload: dict = {}
    for key in inject_keys:
        if key == "ticket":
            inject_payload[key] = {
                "task_id": task.get("task_id"),
                "title": task.get("title"),
                "goal": task.get("goal"),
            }
        elif key == "entry":
            inject_payload[key] = {
                "inputs": task.get("inputs") or [],
                "write_set": task.get("write_set") or [],
                "test_command": task.get("test_command"),
            }
        elif key == "acceptance":
            inject_payload[key] = task.get("acceptance") or []
        elif key == "failed_assertion":
            inject_payload[key] = diagnosis.get("failed_assertion") or task.get("failed_assertion")
        elif key == "actual_output":
            inject_payload[key] = diagnosis.get("actual_output") or task.get("actual_output")
        elif key == "related_changes":
            inject_payload[key] = (
                diagnosis.get("related_changes")
                or task.get("related_changes")
                or task.get("write_set")
                or [])
        else:
            inject_payload[key] = task.get(key) or diagnosis.get(key)
    contract_view = dict(task)
    if inject_keys:
        contract_view["action_inject"] = {"action": action, "slots": inject_payload}
    put("task_contract",
        json.dumps(contract_view, ensure_ascii=False, sort_keys=True, indent=2),
        required=True)

    inputs = {}
    for item in task.get("inputs", []):
        name = item.get("artifact") if isinstance(item, dict) else None
        if not name or CTX.is_sensitive(name):
            continue
        inputs[name] = {"content": read_file(change, name),
                        "version": item.get("version", "")}
    if inputs:
        put("artifacts", json.dumps(inputs, ensure_ascii=False, sort_keys=True), required=False)

    bundle = extract_handoff(graph, task)
    if resolved != "FRESH_CONTEXT" and (bundle["artifacts"] or bundle["decisions"]
                                        or task.get("depends_on")):
        graph_tasks = (graph or {}).get("tasks", [])
        adopts_handoff = any(((t.get("handoff") or {}).get("context")) for t in graph_tasks)
        required = (bool((graph or {}).get("context_governance", {}).get("enabled", False))
                    or bool(task.get("context_strategy")) or adopts_handoff)
        problems = validate_handoff(bundle, policy, required=required)
        if problems:
            raise Rejected("handoff incomplete: " + "; ".join(problems))
        put("handoff", json.dumps(bundle, ensure_ascii=False, sort_keys=True, indent=2),
            required=True)

    for name, sub in (("design", "design.md"), ("acceptance", "acceptance-samples.md"),
                      ("contract", "execution-contract.md")):
        path = change / sub
        if path.is_file():
            put(name, read_file(change, sub))

    specs = _read_tree(change / "specs")
    if specs:
        put("specs", json.dumps(specs, ensure_ascii=False, sort_keys=True),
            version=",".join(sorted(specs)))

    evidence = _read_tree(change / "evidence")
    if evidence:
        put("evidence", json.dumps(evidence, ensure_ascii=False, sort_keys=True))

    # L1/L2 project knowledge: shared, role-filtered, never private history.
    knowledge_roles = policy.get("project_knowledge_roles") or {}
    allowed_knowledge = set(knowledge_roles.get(role, [])) if knowledge_roles.get(role) else None
    if target is not None:
        for name, rel in (
            ("project_profile", ".openspec/project-profile.json"),
            ("architecture_profile", ".openspec/architecture-profile.json"),
            ("code_assets", ".openspec/code-assets.json"),
        ):
            path = Path(target) / rel
            if path.is_file() and (allowed_knowledge is None or name in allowed_knowledge):
                text = path.read_text(encoding="utf-8")
                if len(text) > 60000:
                    text = text[:60000] + "\n### truncated\ntrue\n"
                put(name, text)
    req_path = change / ".flow" / "requirements.json"
    if req_path.is_file() and (allowed_knowledge is None or "requirement_baseline" in allowed_knowledge):
        text = req_path.read_text(encoding="utf-8")
        if len(text) > 60000:
            text = text[:60000] + "\n### truncated\ntrue\n"
        put("requirement_baseline", text)
    reuse_path = change / "evidence" / "reuse-analysis.json"
    if reuse_path.is_file() and (allowed_knowledge is None or "reuse_analysis" in allowed_knowledge):
        text = reuse_path.read_text(encoding="utf-8")
        if len(text) > 60000:
            text = text[:60000] + "\n### truncated\ntrue\n"
        put("reuse_analysis", text)

    impact = None
    if diff_text:
        put("diff", diff_text)
    if not codegraph_query and target is not None:
        codegraph_query = " ".join(
            str(x) for x in (task.get("goal"), task.get("title")) if x)
    if codegraph_query and target is not None:
        impact = CTX.codegraph_impact(target, codegraph_query, root)
        put("codegraph", json.dumps(impact, ensure_ascii=False, sort_keys=True))

    # 2) Strategy filtering happens first; permissions are checked on what would
    # actually be delivered, so a FRESH_CONTEXT review is not rejected merely
    # because an implementer input file exists in the change directory.
    keep: set[str]
    if resolved == "FRESH_CONTEXT":
        keep = {"rules", "role", "task_contract", "specs", "design", "acceptance",
                "diff", "evidence", "standards", "project_profile",
                "architecture_profile", "code_assets", "reuse_analysis",
                "requirement_baseline"}
        if "handoff" in sources:
            raise Rejected("FRESH_CONTEXT must not inherit upstream handoff/history")
        if session_record:
            raise Rejected("FRESH_CONTEXT must not inherit a session")
    elif resolved == "ARTIFACT_ONLY":
        keep = set(sources) - {"implementer_session", "implementer_notes", "reviewer_drafts"}
        if session_record:
            raise Rejected("ARTIFACT_ONLY must not carry session messages")
    elif resolved == "SELECTIVE_CONTEXT":
        chosen = set(selected_sources or task.get("context_inputs") or [])
        if not chosen:
            raise Rejected("SELECTIVE_CONTEXT requires selected_sources/context_inputs")
        unknown = chosen - set(sources)
        if unknown:
            raise Rejected(f"selected sources are not available: {sorted(unknown)}")
        keep = {"rules", "role", "task_contract"} | chosen
        if session_record:
            raise Rejected("SELECTIVE_CONTEXT must not carry session messages")
    else:  # SESSION_RESUME
        if not session_record:
            raise Rejected("SESSION_RESUME requires a validated prior session")
        keep = set(sources) - {"implementer_session", "implementer_notes", "reviewer_drafts"}

    if resolved != "SESSION_RESUME" and session_record is not None:
        raise Rejected("session messages are only allowed for SESSION_RESUME")

    selected = {name: info for name, info in sources.items() if name in keep}
    if not selected:
        raise Rejected("no context sources survive the governance filter")

    # 3) Permission gate on the delivered sources only.
    denied = set(selected) & forbidden
    if denied:
        raise Rejected(f"role {role!r} may not read sources: {sorted(denied)}")
    undeclared = set(selected) - allowed
    if undeclared:
        raise Rejected(f"role {role!r} has no read permission for: {sorted(undeclared)}")

    # 4) Render + contamination checks (session messages are scanned separately).
    body = "\n\n".join(f"### {name}\n{info['text']}" for name, info in selected.items())
    # Contamination is a property of the cross-expert handoff channel. Specs,
    # evidence and acceptance samples may legitimately quote marker strings as
    # test data; sessions are private to the same expert and are never delivered
    # to a reviewer, so they are not scanned here.
    contamination = []
    if "handoff" in selected:
        contamination = _contamination(selected["handoff"]["text"], policy)
    if contamination:
        raise Rejected(f"context contamination detected: {contamination}")

    session_text = ""
    if resolved == "SESSION_RESUME":
        if not session_record or not isinstance(session_record.get("messages"), list):
            raise Rejected("SESSION_RESUME session has no messages")
        session_text = json.dumps({"session_id": session_record.get("session_id"),
                                   "messages": session_record["messages"]},
                                  ensure_ascii=False, sort_keys=True)
        put("session", session_text, version=session_record.get("session_id", ""))

    instruction = (
        "### instruction\n"
        f"Context strategy: {resolved}. "
        "Use only the supplied virtual tools. Do not attempt to read other tasks, "
        "implementer sessions, or reviewer drafts. The task contract and artifacts are already "
        "embedded; propose candidate edits and never mark a gate/task/test complete."
    )
    text = (body + ("\n\n### session\n" + session_text if session_text else "")
            + "\n\n" + instruction)

    # 5) Budget. Required decision/basis/constraint/acceptance content is never dropped.
    budget = token_budget or int(policy.get("budgets", {}).get(
        "fresh_context_tokens" if resolved == "FRESH_CONTEXT" else "default_tokens", 32000))
    estimate = _estimate_tokens(text, policy)
    truncated = False
    dropped: list[str] = []
    if estimate > budget:
        priority = ["session", "codegraph", "requirement_baseline", "code_assets", "project_profile",
                    "architecture_profile", "reuse_analysis", "evidence", "diff", "artifacts", "specs", "acceptance",
                    "contract", "design", "handoff", "task_contract", "role", "rules"]
        for name in priority:
            if estimate <= budget:
                break
            if name not in selected:
                continue
            if name == "handoff":
                raise Rejected("required handoff exceeds the context token budget")
            size = _estimate_tokens(selected[name]["text"], policy)
            selected.pop(name)
            dropped.append(name)
            body = "\n\n".join(f"### {n}\n{i['text']}" for n, i in selected.items())
            text = (body + ("\n\n### session\n" + session_text if session_text else "")
                    + "\n\n" + instruction)
            estimate = _estimate_tokens(text, policy)
            truncated = True
        if estimate > budget:
            raise Rejected("context exceeds token budget even after dropping optional sources")

    if len(text) > max_chars:
        raise Rejected("context exceeds hard character limit")

    provenance = {
        "strategy": resolved,
        "role": role,
        "phase": str(phase),
        "sources": [{"name": n, "sha256": i["sha256"], "bytes": i["bytes"],
                     "version": i.get("version", ""), "required": i.get("required", False)}
                    for n, i in selected.items()],
        "artifact_versions": [a.get("version") for a in bundle.get("artifacts", [])
                              if isinstance(a, dict)],
        "content_hashes": {n: i["sha256"] for n, i in selected.items()},
        "parent_task": (task.get("depends_on") or [None])[0],
        "child_task": task.get("task_id"),
        "session_id": (session_record or {}).get("session_id") if resolved == "SESSION_RESUME" else None,
        "token_estimate": estimate,
        "token_budget": budget,
        "checks": {
            "handoff_complete": resolved != "FRESH_CONTEXT",
            "contamination": "clean",
            "permissions": "allowed",
            "required_preserved": "handoff" not in dropped,
            "truncated": truncated,
            "dropped": dropped,
        },
    }
    required_fields = set(policy.get("provenance", {}).get("required_fields", []))
    missing = required_fields - set(provenance)
    if missing:
        raise NotEvaluated(f"provenance missing fields: {sorted(missing)}")

    return {
        "text": text,
        "layers": {n: {"sha256": i["sha256"], "bytes": i["bytes"]} for n, i in selected.items()},
        "provenance": provenance,
        "handoff": bundle,
        "strategy": resolved,
        "session": session_record if resolved == "SESSION_RESUME" else None,
        "truncated": truncated,
        "bytes": len(text.encode()),
        "codegraph": impact,
        "sensitive_skipped": [name for name in inputs if CTX.is_sensitive(name)],
    }
