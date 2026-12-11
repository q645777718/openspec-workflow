#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""阶段入口门禁：把风险档位、规则包、任务图接到真实工作流入口。

`/sdd` / conductor 在阶段开始时调用本脚本；它是唯一推荐的阶段入口检查，
不是一个可选的独立报告工具。

用法：
    python3 scripts/flow_gate.py start --change-dir openspec/changes/<name> [--phase 0]
    python3 scripts/flow_gate.py phase --change-dir <dir> --phase 3
    python3 scripts/flow_gate.py dispatch --change-dir <dir> --task T01 [--repo DIR]
    python3 scripts/flow_gate.py task-done --change-dir <dir> --task T01 [--repo DIR]
    python3 scripts/flow_gate.py merge --change-dir <dir> [--repo DIR]
    python3 scripts/flow_gate.py done --change-dir <dir> [--repo DIR]
    python3 scripts/flow_gate.py archived --change-dir <dir>
    python3 scripts/flow_gate.py status --change-dir <dir>

退出码：0 PASS；1 FAIL；2 BLOCKED / NOT EVALUATED（不得当 pass）。

规则：
- 未知 phase 直接 FAIL，不静默套用别的阶段规则；
- 规则包完整性失败 ⇒ FAIL，不派发；
- 任务图不存在时 dispatch/task-done/merge 报 NOT EVALUATED（串行 ticket 模式）；
- 测试未实际执行时 merge 报 NOT EVALUATED，不宣称通过。
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ext_common as C  # noqa: E402
import risk_profile as RP  # noqa: E402
import rules_pack as RPK  # noqa: E402
import task_graph as TG  # noqa: E402
import verify as V  # noqa: E402
from wf import codegraph_lifecycle as CG  # noqa: E402

WORKFLOW_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FLOW_DIR = ".flow"


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_repo(change_dir):
    """从 change 目录向上找 git 根；找不到则用 target/openspec/changes/<name> 的祖父目录。"""
    cur = os.path.abspath(change_dir)
    while cur and cur != os.path.dirname(cur):
        if os.path.isdir(os.path.join(cur, ".git")):
            return cur
        # 非 git 目标仓：<target>/openspec/changes/<name> → <target>
        if (os.path.basename(cur) == "changes"
                and os.path.basename(os.path.dirname(cur)) == "openspec"):
            return os.path.dirname(os.path.dirname(cur))
        cur = os.path.dirname(cur)
    return os.path.dirname(os.path.dirname(os.path.abspath(change_dir)))


def flow_dir(change_dir):
    path = os.path.join(change_dir, FLOW_DIR)
    os.makedirs(path, exist_ok=True)
    return path


def write_json(path, payload):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def emit(res, as_json):
    if as_json:
        print(json.dumps({"status": res.status, "lines": res.lines,
                          "artifacts": res.details}, ensure_ascii=False, indent=2))
    else:
        res.print()
    if res.status == C.PASS:
        return 0
    if res.status == C.FAIL:
        return 1
    return 2


def risk_route(change_dir):
    """返回 (tier, payload) 或抛 ValueError（配置/解析失败）。"""
    cfg = RP.load_config(WORKFLOW_ROOT)
    profile = os.path.join(change_dir, "risk-profile.md")
    if not os.path.isfile(profile):
        raise ValueError("缺 risk-profile.md ⇒ 不得默认走 light；先运行 new_change 或补档")
    parsed = RP.parse_profile(profile, cfg)
    if parsed["problems"]:
        raise ValueError("；".join(parsed["problems"]))
    tier, reasons, hits = RP.classify(cfg, parsed["signals"])
    if parsed["declared"] not in RP.TIER_ORDER:
        raise ValueError(f"声明档位非法：{parsed['declared']!r}")
    if RP.TIER_ORDER[parsed["declared"]] < RP.TIER_ORDER[tier]:
        raise ValueError(f"声明档位 {parsed['declared']} 低于计算档位 {tier}；有风险但证据不足不得降级")
    payload = {
        "tier": parsed["declared"],
        "computed_tier": tier,
        "reasons": reasons,
        "required_gates": list(cfg["required_gates"][parsed["declared"]]),
        "archive_gate": cfg.get("archive_gate"),
        "required_artifacts": list(cfg["required_artifacts"][parsed["declared"]]),
        "signals": {k: {"state": v[0], "why": v[1]} for k, v in hits.items()},
        "generated_at": now(),
    }
    return parsed["declared"], payload


def load_rules(change_dir, phase, profile="full", action=None):
    """加载 core + phase 规则包；返回 (payload, error)。

    profile 默认 ``full``，保持既有 flow_gate 调用兼容。
    /sdd 正常路径须显式传 ``slim``（见 runtime-skills/sdd/SKILL.md）。
    slim 与 full 共用同一套权限与门禁规则，只裁剪上下文锚点。
    action 默认按 phase 映射；Phase 3 可显式传 ``implement`` / ``diagnose``。
    """
    profile = (profile or "full").strip().lower() or "full"
    if profile not in {"full", "slim"}:
        return None, f"未知 profile：{profile!r}（只允许 full|slim）"
    cfg = RPK.load_config(WORKFLOW_ROOT)
    if phase not in cfg["phases"]:
        return None, f"未知 phase：{phase!r}（只允许 {sorted(cfg['phases'])}）；不得静默套用其他阶段规则"
    action = (action or RPK.default_action(phase)).strip().lower()
    res, details = RPK.verify(WORKFLOW_ROOT)
    if res.status != C.PASS:
        return None, "规则包完整性校验失败：" + "；".join(
            line.strip("  ✗") for line in res.lines if line.strip().startswith("✗"))
    text, err = RPK.compose_pack(WORKFLOW_ROOT, cfg, phase, profile=profile,
                                 action=action)
    if err:
        return None, f"规则包组装失败：{err}"
    m = RPK.measure_text(text)
    out = flow_dir(change_dir)
    rules_path = os.path.join(out, f"rules-phase-{phase}.md")
    with open(rules_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    inject = []
    try:
        slim_or_full = ((cfg.get("profiles") or {}).get("slim") or {}).get("phases", {}).get(phase) \
            if profile == "slim" else cfg["phases"].get(phase)
        inject = (((slim_or_full or {}).get("actions") or {}).get(action) or {}).get("inject") or []
    except Exception:  # noqa: BLE001
        inject = []
    payload = {
        "phase": phase,
        "profile": profile,
        "action": action,
        "inject": list(inject),
        "loaded": ["core", f"phase-{phase}", f"profile-{profile}", f"action-{action}"],
        "core_invariants": details.get("core_invariants", []),
        "phase_anchors": details.get("phases", {}).get(phase, {}).get("anchors", []),
        "tokens": m["tokens"],
        "chars": m["chars"],
        "lines": m["lines"],
        "method": m["method"],
        "rules_file": rules_path,
        "generated_at": now(),
    }
    write_json(os.path.join(out, f"load-phase-{phase}.json"), payload)
    return payload, None


def load_gate_na_rules(root):
    """读取配置清单中每个门禁的可选 `na_rule`（单行文本）。

    不存在 `na_rule` 的门禁不得因缺 paths/产物而自动视为 N/A。
    """
    path = os.path.join(root, "openspec", "config.yaml")
    if not os.path.isfile(path):
        return {}
    out, cur = {}, None
    in_gates = False
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if re.match(r"^gates:\s*$", line):
                in_gates = True
                continue
            if in_gates and re.match(r"^\S", line):
                break
            if not in_gates:
                continue
            m = re.match(r"^  ([A-Za-z0-9_]+):\s*$", line)
            if m:
                cur = m.group(1)
                continue
            m = re.match(r"^    na_rule:\s*(.+?)\s*$", line)
            if cur and m:
                out[cur] = m.group(1).strip().strip("'\"")
    return {k: v for k, v in out.items() if v}


def _na_reason_from_row(row):
    cell = (row or {}).get("被审产物集", "")
    m = re.search(r"N/A\s*[:：]\s*(.+)", cell)
    if not m:
        return ""
    reason = m.group(1).strip()
    return reason if len(reason) >= 8 and not C.is_placeholder(reason) else ""


def required_gates_for(change_dir, archived=False):
    """按当前风险档位 + 配置清单取必需门禁；route 与当前档位不一致时 fail closed。"""
    cfg = RP.load_config(WORKFLOW_ROOT)
    tier, _route = risk_route(change_dir)
    route_path = os.path.join(change_dir, FLOW_DIR, "route.json")
    if os.path.isfile(route_path):
        saved = C.load_json(route_path)
        if saved.get("tier") != tier:
            raise ValueError(
                f"route.json 的 tier={saved.get('tier')!r} 与当前风险档位 {tier!r} 不一致 ⇒ 重跑 start")
    gates = list(cfg["required_gates"][tier])
    if archived and cfg.get("archive_gate"):
        gates.append(cfg["archive_gate"])
    return tier, gates


def baseline_evaluate(change_dir, gate_ids, workflow_root=None, repo_root=None):
    """复算必需门禁 baseline-hash，返回 (failures, not_evaluated, notes)。

    规则：
    - 可复算且匹配 ⇒ note（通过）；
    - 可复算但不匹配 ⇒ failures；
    - 不可复算/缺记录 ⇒ not_evaluated，**不得**静默通过；
    - 仅当 config 声明 `na_rule` 且 workpad 行有可核对 `N/A: 理由` 时，才接受 N/A。
    """
    root = workflow_root or WORKFLOW_ROOT
    target_root = repo_root or default_repo(change_dir)
    name = os.path.basename(os.path.normpath(change_dir))
    gates = RP.parse_gates(os.path.join(change_dir, "workpad.md"))
    paths = V.load_gate_paths(root)
    na_rules = load_gate_na_rules(root)
    failures, not_evaluated, notes = [], [], []
    for gid in gate_ids:
        row = gates.get(gid)
        if not row:
            not_evaluated.append(f"{gid}: 缺门禁记录行 ⇒ 必需门禁未评估")
            continue
        rels = V.gate_files(paths, gid, name, target_root)
        if not rels:
            reason = _na_reason_from_row(row)
            rule = na_rules.get(gid, "")
            if rule and reason:
                notes.append(f"{gid}: N/A 接受（理由：{reason}；规则依据：{rule}）")
            else:
                not_evaluated.append(
                    f"{gid}: 不可复算（缺产物/配置/契约落地集），且无合法 N/A 理由与规则依据")
            continue
        want = V.aggregate(rels, target_root)
        got = row.get("baseline-hash", "")
        if got != want:
            failures.append(f"{gid}: baseline-hash 过期/不符（台账 {got or '空'} ≠ 复算 {want}）")
        else:
            notes.append(f"{gid}: baseline-hash {want} 与当前产物一致")
    return failures, not_evaluated, notes


def _apply_baseline(res, change_dir, archived=False):
    try:
        tier, gates = required_gates_for(change_dir, archived=archived)
    except ValueError as exc:
        res.add(False, str(exc))
        return
    res.note(f"必需门禁（tier={tier}，{'archived' if archived else 'done'}）= {gates}")
    failures, ne, notes = baseline_evaluate(change_dir, gates)
    for note in notes:
        res.note(f"门禁基准: {note}")
    for failure in failures:
        res.add(False, f"门禁基准: {failure}")
    for item in ne:
        res.ne(f"门禁基准: {item}")


def build_res(name):
    return C.Result(name)


def _codegraph_lifecycle(change_dir, res):
    """Record CodeGraph lifecycle state at the real Phase 0 entry.

    Consent is a one-time, per-target authorization (granted by a human). Without
    it we record an explicit DEGRADED state and continue; we never silently skip
    and never auto-write a target repo without authorization.
    """
    target = default_repo(change_dir)
    path = os.path.join(flow_dir(change_dir), "codegraph-lifecycle.json")
    if not CG.has_consent(target, WORKFLOW_ROOT):
        payload = {"status": "DEGRADED", "target": target, "at": now(),
                   "reason": "codegraph consent absent; lifecycle skipped (grant via wf.codegraph_lifecycle.grant_consent)"}
        write_json(path, payload)
        res.note("CodeGraph 生命周期: DEGRADED（未授权自动 init；见 .flow/codegraph-lifecycle.json）")
        return
    try:
        payload = CG.ensure(target, WORKFLOW_ROOT, auto_init=True, auto_sync=True, timeout=120)
    except Exception as exc:  # noqa: BLE001 - a broken lifecycle must be visible, not fatal here
        payload = {"status": "DEGRADED", "reason": f"lifecycle error: {type(exc).__name__}: {exc}"}
    payload["target"] = target
    payload["at"] = now()
    write_json(path, payload)
    status = payload.get("status")
    if status == "OK":
        res.note(f"CodeGraph 生命周期: OK（fingerprint {str(payload.get('fingerprint',''))[:12]}）")
    else:
        res.note(f"CodeGraph 生命周期: {status} —— {payload.get('reason','')}")


_PHASE_CONTEXT = {
    "0": {"owner": "product-manager", "task_id": "P0-context",
          "query": "project background, existing capabilities and constraints"},
    "1": {"owner": "engineering-software-architect", "task_id": "P1-context",
          "query": "project architecture, patterns and module boundaries"},
    "2": {"owner": "project-manager-senior", "task_id": "P2-review",
          "query": "project architecture review"},
    "3": {"owner": "engineering-backend-architect", "task_id": "P3-context",
          "query": "project architecture and reusable implementation candidates"},
    "4": {"owner": "engineering-code-reviewer", "task_id": "P4-review",
          "query": "project architecture review"},
    "5": {"owner": "engineering-technical-writer", "task_id": "P5-context",
          "query": "project architecture and archived change context"},
}


def _phase_context_owner(change_dir, phase):
    """Phase 3 follows the task-graph owner when one is declared."""
    spec = _PHASE_CONTEXT[str(phase)]
    owner = spec["owner"]
    if str(phase) != "3":
        return owner
    graph_path = os.path.join(change_dir, "task-graph.json")
    if not os.path.isfile(graph_path):
        return owner
    try:
        graph = C.load_json(graph_path)
        if not isinstance(graph, dict):
            return owner
        tasks = graph.get("tasks")
        if not isinstance(tasks, list):
            return owner
        for task in tasks:
            candidate = task.get("owner") if isinstance(task, dict) else None
            if candidate:
                return candidate
    except Exception:  # noqa: BLE001 - malformed graph must not crash the gate
        return owner
    return owner


def _write_phase_context(path, phase, owner, status, *, provenance=None, layers=None,
                         codegraph=None, size=0, error=None):
    payload = {
        "phase": str(phase),
        "owner": owner,
        "status": status,
        "layers": sorted(layers or []),
        "provenance": provenance,
        "bytes": size,
        "codegraph": codegraph,
        "generated_at": now(),
    }
    if error:
        payload["error"] = error
    write_json(path, payload)
    return payload


def _phase_zero_context_ready(change_dir, res):
    """Phase 1+ may not proceed while Phase 0 has no real CodeGraph context."""
    if not _codebase_aware(change_dir):
        return True
    path = os.path.join(flow_dir(change_dir), "project-context-phase-0.json")
    if not os.path.isfile(path):
        res.ne("项目知识上下文: 缺 Phase 0 记录 ⇒ 先运行 start --phase 0")
        return False
    try:
        with open(path, encoding="utf-8") as fh:
            payload = json.load(fh)
    except (OSError, ValueError):
        res.ne("项目知识上下文: Phase 0 记录不可读")
        return False
    if not isinstance(payload, dict):
        res.ne("项目知识上下文: Phase 0 记录格式非法")
        return False
    if payload.get("status") != "OK":
        res.ne("项目知识上下文: Phase 0 未真实消费（"
               + str(payload.get("status") or "unknown") + "）⇒ 不得进入后续阶段")
        return False
    return True


def _phase_project_context(change_dir, target, phase, res, *, strict=None):
    """Assemble and persist role-specific project knowledge for every phase.

    Phase 0 runs at scaffold/alignment time, before CodeGraph consent may exist;
    it records a DEGRADED context but does not block the scaffold. Phase 1+
    requires the Phase 0 record to be OK, and a codebase-aware change may only
    pass when CodeGraph was actually queried and returned hits. Missing/failed
    context is never silently treated as a successful injection.
    """
    phase = str(phase)
    if strict is None:
        strict = phase != "0"
    if not _codebase_aware(change_dir):
        return
    spec = _PHASE_CONTEXT.get(phase)
    if spec is None:
        res.ne(f"项目知识上下文: 未知 Phase {phase}（无装配规则）")
        return
    owner = _phase_context_owner(change_dir, phase)
    task = {"task_id": spec["task_id"], "owner": owner, "inputs": [], "depends_on": []}
    path = os.path.join(flow_dir(change_dir), f"project-context-phase-{phase}.json")

    def blocked(message):
        if strict:
            res.add(False, message)
        else:
            res.note(message)

    try:
        from wf import context_governance as GOV
    except Exception as exc:  # noqa: BLE001
        _write_phase_context(path, phase, owner, "FAILED",
                             error=f"{type(exc).__name__}: {exc}")
        blocked(f"项目知识上下文: Phase {phase} 装配不可用（{type(exc).__name__}）")
        return
    try:
        out = GOV.assemble(Path(change_dir), Path(WORKFLOW_ROOT), phase=phase, task=task,
                           target=Path(target), codegraph_query=spec["query"])
    except Exception as exc:  # noqa: BLE001
        _write_phase_context(path, phase, owner, "FAILED",
                             error=f"{type(exc).__name__}: {exc}")
        blocked(f"项目知识上下文: Phase {phase} 装配失败（{type(exc).__name__}）")
        return
    codegraph = out.get("codegraph") or {}
    if not isinstance(codegraph, dict):
        codegraph = {}
    hit_count = codegraph.get("hit_count")
    if hit_count is None:
        hit_count = len(codegraph.get("hits") or [])
    try:
        hits_present = int(hit_count or 0) > 0
    except (TypeError, ValueError):
        hits_present = False
    ok = codegraph.get("status") == "OK" and hits_present
    status = "OK" if ok else "DEGRADED"
    payload = _write_phase_context(
        path, phase, owner, status,
        provenance=out.get("provenance"), layers=out.get("layers"),
        codegraph=codegraph, size=out.get("bytes", 0))
    if ok:
        res.note(f"项目知识上下文: Phase {phase} 已注入（layers={len(payload['layers'])}，"
                 f"CodeGraph hits={hit_count}）")
    else:
        reason = codegraph.get("reason") or codegraph.get("status") or "无命中"
        message = f"项目知识上下文: Phase {phase} CodeGraph 未真实消费（{reason}）"
        if strict:
            res.ne(message)
        else:
            res.note(message)


def _requirement_hardening(change_dir) -> bool:
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import capabilities as _CAP
    except Exception:  # noqa: BLE001
        # Capability resolution unavailable: fail closed for the frozen constraint.
        return True
    return _CAP.enabled(change_dir, "requirement_hardening")


def _requirement_entry(change_dir, res):
    if not _requirement_hardening(change_dir):
        return
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import requirements as _R
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"requirement-entry: 不可评估（{type(exc).__name__}）")
        return
    if not _R.store_path(change_dir).is_file():
        _R.save(change_dir, _R.empty(change_dir))
        res.note("requirement-entry: 访谈状态已初始化（exploring）")


def _latest_scope_decision(store):
    from wf.decision.gate import latest_scope_decision as _latest
    return _latest(store)


def _requirement_gate(change_dir, phase, res):
    if not _requirement_hardening(change_dir) or str(phase) not in ("1", "2", "3", "4", "5"):
        return
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import requirements as _R
        from wf.decision.store import DecisionStore
        from wf.decision.model import APPROVED_STATUSES
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"requirement-hardening: 不可评估（{type(exc).__name__}）")
        return
    try:
        hmac_key = _R.key_from_env()
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"requirement-hardening: 签名密钥不可用（{type(exc).__name__}: {exc}）")
        return
    try:
        data = _R.load(change_dir)
    except (OSError, ValueError) as exc:
        res.add(False, f"requirement-hardening: store 不可读（{type(exc).__name__}: {exc}）")
        return
    problems = _R.verify(data, hmac_key=hmac_key, require_signature=True,
                         require_independent_review=True)
    if not data.get("project_context") or not data["project_context"].get("fingerprint"):
        problems.append("missing project-context evidence (run req_ctl context)")
    if problems:
        res.add(False, "requirement-hardening: " + "；".join(problems))
        return
    baseline = data.get("baseline") or {}
    decision_id = baseline.get("decision_id") or ""
    try:
        store = DecisionStore(Path(change_dir) / ".decisions")
        store_ok, store_problems = store.verify()
        record = store.load(decision_id) if decision_id else None
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"requirement-hardening: 决策库不可读（{type(exc).__name__}）")
        return
    if not store_ok:
        res.add(False, "requirement-hardening: 决策库自校验失败（"
                       + "；".join(store_problems) + "）")
        return
    latest_scope = _latest_scope_decision(store)
    if latest_scope and latest_scope != decision_id:
        res.add(False, f"requirement-hardening: 基线决策 {decision_id} 不是最新已批准 "
                       f"scope 决策 {latest_scope}（疑似回滚）")
        return
    if not record or record.status not in APPROVED_STATUSES:
        res.add(False, "requirement-hardening: 基线决策未获真实批准")
        return
    if record.decision_type != "requirement_scope":
        res.add(False, f"requirement-hardening: 基线决策类型 {record.decision_type!r} ≠ requirement_scope")
        return
    if record.input_hash != baseline.get("hash"):
        res.add(False, "requirement-hardening: 决策未绑定当前基线哈希")
        return
    response = record.latest_response() or {}
    trust = response.get("trust") or response.get("source") or "none"
    try:
        from wf.decision.policy import DecisionPolicy
        if not DecisionPolicy().trust_ok(record.decision_level, trust,
                                         identity_verified=bool(response.get("identity_verified"))):
            res.add(False, f"requirement-hardening: 决策 trust={trust} 不足")
            return
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"requirement-hardening: trust 校验失败（{type(exc).__name__}）")
        return
    res.note(f"requirement-hardening: baseline v{(data.get('baseline') or {}).get('version')} OK")


def _codebase_aware(change_dir) -> bool:
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import capabilities as _CAP
    except Exception:  # noqa: BLE001
        return True
    return _CAP.enabled(change_dir, "codebase_aware")


def _codebase_aware_gate(change_dir, target, phase, res):
    """CB09 hard gate for opted-in changes: invalid/missing project knowledge blocks."""
    if not _codebase_aware(change_dir):
        return
    if str(phase) not in ("1", "2", "3", "4", "5"):
        return
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import project_discovery as _PD
        from wf import codegraph_lifecycle as _CG
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"codebase-aware 门禁不可评估: {type(exc).__name__}")
        return
    prof = os.path.join(target, ".openspec", "project-profile.json")
    if not os.path.isfile(prof):
        res.add(False, "codebase-aware: 缺项目画像（先运行 targetctl.py profile）")
    else:
        ok, reason = _PD.profile_is_fresh(target, WORKFLOW_ROOT)
        if not ok:
            res.add(False, f"codebase-aware: 项目画像 {reason}")
    arch_payload = {}
    arch = os.path.join(target, ".openspec", "architecture-profile.json")
    if not os.path.isfile(arch):
        res.add(False, "codebase-aware: 缺架构画像")
    else:
        try:
            payload = json.loads(open(arch, encoding="utf-8").read())
        except (OSError, json.JSONDecodeError):
            res.add(False, "codebase-aware: 架构画像不可解析")
        else:
            arch_payload = payload
            if payload.get("dependency_violations"):
                res.add(False, f"codebase-aware: 架构违规依赖 {len(payload['dependency_violations'])} 条")
            try:
                current = _CG.fingerprint(target, WORKFLOW_ROOT)["sha256"]
                if payload.get("fingerprint") and payload["fingerprint"] != current:
                    res.add(False, "codebase-aware: 架构画像指纹过期")
            except Exception as exc:  # noqa: BLE001
                res.add(False, f"codebase-aware: 架构指纹检查失败 {type(exc).__name__}")
    reuse = os.path.join(change_dir, "evidence", "reuse-analysis.json")
    if not os.path.isfile(reuse):
        res.add(False, "codebase-aware: 缺复用分析 evidence/reuse-analysis.json")
    else:
        try:
            payload = json.loads(open(reuse, encoding="utf-8").read())
        except (OSError, json.JSONDecodeError):
            res.add(False, "codebase-aware: 复用分析不可解析")
        else:
            executed = [s for s in payload.get("searches", []) if s.get("executed")]
            if len(executed) < 2:
                res.add(False, "codebase-aware: 复用分析实际检索 <2")
            if payload.get("decision") in ("REUSE", "EXTEND", "REFACTOR") and not payload.get("candidates"):
                res.add(False, "codebase-aware: 复用结论缺候选源码证据")
            if payload.get("decision") == "NEW" and not payload.get("reason"):
                res.add(False, "codebase-aware: NEW 缺必要性理由")
            if payload.get("decision") == "NEW":
                try:
                    from wf import code_assets as _CA
                    check = _CA.verify_search_evidence(payload)
                except Exception as exc:  # noqa: BLE001 - fail closed
                    res.add(False, f"codebase-aware: NEW 查询证据不可评估（{type(exc).__name__}）")
                else:
                    if not check["ok"]:
                        res.add(False, "codebase-aware: NEW 查询证据不可信（"
                                + "；".join(check["problems"][:3]) + "）")
            requirement = str(payload.get("requirement") or "")
            infra = any(k in requirement for k in ("幂等", "锁", "缓存", "消息", "线程池", "重试", "事务"))
            triggers = []
            if arch_payload.get("project_style") == "unknown":
                triggers.append("technology_route")
            if payload.get("decision") == "NEW" and infra:
                triggers.append("sdd_engineering_decision")
            if triggers:
                try:
                    from wf.decision import DecisionGate
                    verdict = DecisionGate(change_dir).evaluate(
                        phase=str(phase), decision_types=triggers)
                    if not verdict.ok:
                        res.add(False, "codebase-aware: 架构/复用重大决策未获人工批准（"
                                + ", ".join(triggers) + "）")
                except Exception as exc:  # noqa: BLE001
                    res.add(False, f"codebase-aware: 决策门禁不可评估（{type(exc).__name__}）")
    state = os.path.join(target, ".codegraph", "lifecycle.json")
    if os.path.isfile(state):
        try:
            st = json.loads(open(state, encoding="utf-8").read())
            current = _CG.fingerprint(target, WORKFLOW_ROOT)["sha256"]
            if st.get("fingerprint") != current:
                res.add(False, "codebase-aware: 索引指纹过期（重新 ensure/sync）")
        except (OSError, json.JSONDecodeError):
            res.add(False, "codebase-aware: 索引状态不可解析")
    else:
        res.add(False, "codebase-aware: 无索引生命周期状态 ⇒ 先在 start 自动 init 或授予 consent（不得无索引继续）")


def _project_cognition_note(change_dir, res):
    """Surface project-profile freshness at the real entry (read-only)."""
    target = default_repo(change_dir)
    profile = os.path.join(target, ".openspec", "project-profile.json")
    try:
        from wf import project_discovery as PD
        from wf import architecture_profiler as AP
        from wf import code_assets as CA
    except Exception as exc:  # noqa: BLE001
        res.note(f"项目画像: NOT EVALUATED（{type(exc).__name__}）")
        return
    need = not os.path.isfile(profile)
    if not need:
        ok, reason = PD.profile_is_fresh(target, WORKFLOW_ROOT)
        need = not ok
        if not ok:
            res.note(f"项目画像: STALE —— {reason}（自动刷新）")
    if need:
        try:
            PD.write_profile(target, WORKFLOW_ROOT)
            AP.write_profile(target, WORKFLOW_ROOT)
            os.makedirs(os.path.join(target, ".openspec"), exist_ok=True)
            assets = CA.discover(target, WORKFLOW_ROOT)
            with open(os.path.join(target, ".openspec", "code-assets.json"), "w",
                      encoding="utf-8") as fh:
                json.dump(assets, fh, ensure_ascii=False, indent=2)
            res.note("项目画像: 已自动生成/刷新（project/architecture/code-assets）")
        except Exception as exc:  # noqa: BLE001
            res.note(f"项目画像: DEGRADED（自动画像失败：{type(exc).__name__}）")
        return
    res.note("项目画像: OK")


def cmd_start(args):
    res = build_res("start")
    change_dir = os.path.abspath(args.change_dir)
    if os.path.isdir(change_dir):
        _requirement_entry(change_dir, res)
    if not os.path.isdir(change_dir):
        res.add(False, f"change 目录不存在：{change_dir}")
        return emit(res, args.json)
    try:
        tier, route = risk_route(change_dir)
    except ValueError as exc:
        res.add(False, str(exc))
        return emit(res, args.json)
    res.note(f"风险档位 = {tier}（计算 {route['computed_tier']}）")
    if route["reasons"]:
        for reason in route["reasons"]:
            res.note(reason)
    # 真实入口：start 也走风险机械核对（plan 阶段）
    risk_res = RP.check_change(change_dir, WORKFLOW_ROOT, "plan")
    for line in risk_res.lines:
        if line.strip().startswith("✗"):
            res.add(False, line.strip("  ✗"))
    if risk_res.status == C.FAIL:
        res.add(False, "风险档位机械核对未通过 ⇒ 不进入 Phase 0")
    profile = getattr(args, "profile", None) or "full"
    action = getattr(args, "action", None) or None
    rules, err = load_rules(change_dir, args.phase, profile=profile, action=action)
    if err:
        res.add(False, err)
    else:
        res.note(
            f"规则包已加载：{rules['loaded']}；profile={rules.get('profile')} "
            f"action={rules.get('action')}；{rules['tokens']} tokens（{rules['method']}）")
    decision_ok, decision = _decision_check(change_dir, args.phase, entry=True)
    if not decision_ok:
        res.add(False, "人工决策门禁: " + _decision_reason(decision))
    else:
        res.note(f"人工决策门禁: {decision.get('mode')}（无阻塞）")
    _codegraph_lifecycle(change_dir, res)
    _project_cognition_note(change_dir, res)
    if not err:
        phase_ready = str(args.phase) == "0" or _phase_zero_context_ready(change_dir, res)
        if phase_ready:
            _phase_project_context(change_dir, default_repo(change_dir), args.phase, res)
    if res.status == C.PASS:
        write_json(os.path.join(flow_dir(change_dir), "route.json"), route)
        res.note(f"route -> {os.path.join(change_dir, FLOW_DIR, 'route.json')}")
    return emit(res, args.json)


def cmd_phase(args):
    res = build_res(f"phase-{args.phase}")
    change_dir = os.path.abspath(args.change_dir)
    if not os.path.isdir(change_dir):
        res.add(False, f"change 目录不存在：{change_dir}")
        return emit(res, args.json)
    route_path = os.path.join(change_dir, FLOW_DIR, "route.json")
    if not os.path.isfile(route_path):
        res.add(False, "缺 .flow/route.json ⇒ 先运行 flow_gate.py start（阶段入口不可绕过）")
        return emit(res, args.json)
    profile = getattr(args, "profile", None) or "full"
    action = getattr(args, "action", None) or None
    rules, err = load_rules(change_dir, args.phase, profile=profile, action=action)
    if err:
        res.add(False, err)
    else:
        res.note(
            f"规则包已加载：{rules['loaded']}；profile={rules.get('profile')} "
            f"action={rules.get('action')}；{rules['tokens']} tokens（{rules['method']}）")
    graph_path = os.path.join(change_dir, "task-graph.json")
    if args.phase == "3" and os.path.isfile(graph_path):
        graph = C.load_json(graph_path)
        workpad = os.path.join(change_dir, "workpad.md")
        tres = TG.validate_graph(WORKFLOW_ROOT, graph, workpad, "plan",
                                 repo_root=args.repo or default_repo(change_dir))
        if tres.status != C.PASS:
            for line in tres.lines:
                if line.strip().startswith("✗"):
                    res.add(False, f"任务图 preflight: {line.strip('  ✗')}")
        else:
            res.note("任务图 preflight PASS（DAG/写集/状态链）")
    decision_ok, decision = _decision_check(change_dir, args.phase)
    if not decision_ok:
        res.add(False, "人工决策门禁: " + _decision_reason(decision))
    else:
        res.note(f"人工决策门禁: {decision.get('mode')}（无阻塞）")
    _codebase_aware_gate(change_dir, args.repo or default_repo(change_dir), args.phase, res)
    _requirement_gate(change_dir, args.phase, res)
    phase_ready = True
    if str(args.phase) != "0":
        phase_ready = _phase_zero_context_ready(change_dir, res)
    if not err and phase_ready:
        _phase_project_context(change_dir, args.repo or default_repo(change_dir), args.phase, res)
    return emit(res, args.json)


def _graph_and_workpad(change_dir):
    graph_path = os.path.join(change_dir, "task-graph.json")
    if not os.path.isfile(graph_path):
        return None, None, "缺 task-graph.json"
    return C.load_json(graph_path), os.path.join(change_dir, "workpad.md"), None


def _decision_reason(verdict):
    parts = []
    if verdict.get("status") == "NEEDS_DECISION":
        parts.append("NEEDS_DECISION")
    if verdict.get("missing"):
        parts.append("缺：" + ", ".join(verdict["missing"]))
    for row in verdict.get("pending") or []:
        parts.append(f"待：{row.get('decision_id')} {row.get('decision_type')}")
    for row in verdict.get("invalid") or []:
        parts.append(f"无效：{row.get('decision_id')} {row.get('reason')}")
    if verdict.get("next_action"):
        parts.append("下一步：" + verdict["next_action"])
    if not parts:
        parts.append("; ".join(verdict.get("notes") or ["blocked"]))
    return "；".join(parts)


def _decision_check(change_dir, phase, task_id=None, decision_types=None, *, entry=False):
    """Fail closed when a required human decision is missing.

    `entry=True` is used by `start`: a fresh change has no decisions yet, so
    missing required types are announced but do not block Phase 0 from opening.
    Pending/invalid decisions still block.
    """
    try:
        from wf.decision import DecisionGate
        gate = DecisionGate(change_dir)
        verdict = gate.evaluate(phase=phase, task_id=task_id,
                                decision_types=decision_types or [])
        payload = verdict.to_dict()
        pending = payload.get("pending") or []
        invalid = payload.get("invalid") or []
        missing = payload.get("missing") or []
        if entry and not pending and not invalid:
            # Opening a phase may precede the decisions that phase will request.
            payload = dict(payload)
            payload["mode"] = "entry-pending" if (missing or payload.get("mode") == "unconfigured") else payload.get("mode")
            payload["notes"] = list(payload.get("notes") or []) + [
                f"entry: {len(missing)} phase-{phase} decision type(s) will be requested during the phase"]
            return True, payload
        try:
            from wf import capabilities as _CAP
            if (_CAP.is_current_profile(change_dir)
                    and payload.get("mode") == "unconfigured"):
                init_cmd = (f"python3 scripts/decision_ctl.py init --change-dir {change_dir} "
                            "--host <host> --all-phase")
                present_cmd = (f"python3 scripts/decision_ctl.py present --change-dir "
                               f"{change_dir} --format zcode")
                return False, {
                    "mode": "unconfigured", "status": "NEEDS_DECISION",
                    "notes": ["decision gate unconfigured but the capability "
                              "policy requires enforcement (current profile)"],
                    "next_action": (f"先执行 `{init_cmd}` 配置门禁；再执行 `{present_cmd}` "
                                    "取得 question/options/challenge，用宿主原生弹窗取得真实响应后 "
                                    "`decision_ctl respond`；不得继续当前阶段"),
                }
        except Exception as exc:  # noqa: BLE001 - resolver failure must fail closed
            return False, {
                "mode": "error", "status": "NEEDS_DECISION",
                "notes": [f"capability resolver failed: {type(exc).__name__}: {exc}"],
                "next_action": "修复 capability 解析后重试；不得继续当前阶段",
            }
        if not verdict.ok:
            payload = dict(payload)
            payload["status"] = "NEEDS_DECISION"
            payload["next_action"] = (
                f"缺类型先用 `python3 scripts/decision_ctl.py request --change-dir {change_dir} "
                "--type <type> --phase <phase> --question <question>` 创建；"
                f"pending 用 `python3 scripts/decision_ctl.py present --change-dir {change_dir} "
                "--format zcode` 取得 AskUserQuestion 参数，经宿主原生弹窗取得真实响应后 respond；"
                "不得继续当前阶段")
        return verdict.ok, payload
    except Exception as exc:  # noqa: BLE001 - a broken store must not pass
        return False, {"mode": "error", "notes": [f"decision gate error: {exc}"]}


def _find_task(graph, task_id):
    for task in graph.get("tasks", []):
        if task.get("task_id") == task_id:
            return task
    return None


def cmd_dispatch(args):
    res = build_res(f"dispatch-{args.task}")
    _requirement_gate(os.path.abspath(args.change_dir), "3", res)
    change_dir = os.path.abspath(args.change_dir)
    graph, workpad, err = _graph_and_workpad(change_dir)
    if err:
        res.ne(f"{err} ⇒ 串行 ticket 模式；本命令不适用，不得伪造任务图通过")
        return emit(res, args.json)
    tres = TG.validate_graph(WORKFLOW_ROOT, graph, workpad, "plan",
                             repo_root=args.repo or default_repo(change_dir))
    if tres.status != C.PASS:
        for line in tres.lines:
            if line.strip().startswith("✗"):
                res.add(False, f"任务图: {line.strip('  ✗')}")
    task = _find_task(graph, args.task)
    if not task:
        res.add(False, f"任务不存在：{args.task}")
        return emit(res, args.json)
    status = task.get("status")
    if status == "blocked":
        res.skip(f"{args.task} 处于 blocked：{task.get('blocked_reason') or '（未写原因）'}")
        res.details["task"] = task
        return emit(res, args.json)
    if status not in ("pending", "ready"):
        res.add(False, f"{args.task} 当前状态 {status!r} 不可派发（需 pending/ready）")
    done = {t.get("task_id") for t in graph.get("tasks", []) if t.get("status") == "done"}
    unmet = [d for d in task.get("depends_on", []) if d not in done]
    if unmet:
        res.add(False, f"{args.task} 依赖未完成：{unmet}")
    if (graph.get("collaboration") or {}).get("mode") == "isolated_parallel" \
            and not task.get("worktree"):
        res.add(False, f"{args.task} 隔离并行缺 worktree")
    decision_ok, decision = _decision_check(change_dir, "3", args.task,
                                             task.get("decision_types") or [])
    if not decision_ok:
        res.add(False, "人工决策门禁: " + _decision_reason(decision))
    else:
        res.note(f"人工决策门禁: {decision.get('mode')}（无阻塞）")
    if res.status == C.PASS:
        payload = {"task_id": args.task, "owner": task.get("owner"),
                   "mode": (graph.get("collaboration") or {}).get("mode"),
                   "write_set": task.get("write_set"),
                   "test_command": task.get("test_command"),
                   "worktree": task.get("worktree"), "generated_at": now()}
        write_json(os.path.join(flow_dir(change_dir), f"dispatch-{args.task}.json"), payload)
        res.note(f"可派发：owner={payload['owner']} mode={payload['mode']}")
        res.note(f"写集：{payload['write_set']}")
    return emit(res, args.json)


def _decision_consistency_gate(change_dir, res, *, extra_paths=None, ticket_id=None):
    """Reuse decision-consistency for ticket acceptance (task-done / ticket-accept).

    Unconfigured gate ⇒ skip (serial changes may not have opted in).
    Declared decision_refs with boundary conflicts ⇒ FAIL with concrete problems.

    When ``ticket_id`` is set, only that ticket's artifacts / deps are checked;
    change-level ``verify.py decision-consistency`` still scans the whole change.
    """
    try:
        from wf.decision import open_store, load_config
        from wf.decision.consistency import check_change_consistency
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"decision-consistency 不可用：{exc}")
        return
    config = load_config(change_dir)
    if config is None:
        res.note("decision-consistency: 未配置决策门禁 ⇒ 跳过边界核")
        return
    store = open_store(change_dir, config)
    name = os.path.basename(os.path.abspath(change_dir))
    records = list(store.find(change_id=name))
    result = check_change_consistency(
        change_dir, records, require_boundary=True, extra_paths=extra_paths,
        ticket_id=ticket_id)
    if not result.get("artifact_count") and not result.get("checked"):
        res.note("decision-consistency: 无 decision_refs 产物 ⇒ 跳过")
        return
    if result["ok"]:
        scope = f" ticket={ticket_id}" if ticket_id else ""
        res.note(
            f"decision-consistency: PASS checked={result['checked']} "
            f"effective={result['effective_count']}{scope}")
        return
    for problem in result["problems"]:
        res.add(False, f"decision-consistency: {problem}")


def _write_accept_marker(change_dir, *, kind, item_id, status, **extra):
    """Write/overwrite accept marker so a later FAIL invalidates a prior PASS."""
    name = f"{kind}-{item_id}.json"
    payload = {
        "status": status,
        "generated_at": now(),
        "decision_consistency": status == C.PASS,
        **extra,
    }
    if kind == "ticket-accept":
        payload["ticket_id"] = item_id
    else:
        payload["task_id"] = item_id
    write_json(os.path.join(flow_dir(change_dir), name), payload)
    return payload


def cmd_task_done(args):
    res = build_res(f"task-done-{args.task}")
    _requirement_gate(os.path.abspath(args.change_dir), "3", res)
    change_dir = os.path.abspath(args.change_dir)
    graph, workpad, err = _graph_and_workpad(change_dir)
    if err:
        res.ne(f"{err} ⇒ 串行 ticket 模式；本命令不适用（请用 ticket-accept）")
        return emit(res, args.json)
    task = _find_task(graph, args.task)
    if not task:
        res.add(False, f"任务不存在：{args.task}")
        return emit(res, args.json)
    if task.get("status") != "done":
        res.add(False, f"{args.task} 当前状态 {task.get('status')!r} ≠ done；不得提前验收")
    tres = TG.validate_graph(WORKFLOW_ROOT, graph, workpad, "done",
                             repo_root=args.repo or default_repo(change_dir))
    if tres.status != C.PASS:
        for line in tres.lines:
            if line.strip().startswith("✗"):
                res.add(False, f"完成态: {line.strip('  ✗')}")
    decision_ok, decision = _decision_check(change_dir, "3", args.task,
                                             task.get("decision_types") or [])
    if not decision_ok:
        res.add(False, "人工决策门禁: " + _decision_reason(decision))
    _decision_consistency_gate(change_dir, res, ticket_id=args.task)
    marker = _write_accept_marker(
        change_dir, kind="task-done", item_id=args.task, status=res.status,
        lines=[ln for ln in res.lines if "decision-consistency" in ln][-5:])
    if res.status == C.PASS:
        res.note("输出文件/测试证据/双轴评审/workpad/decision-consistency 均通过")
    else:
        res.note(f"task-done 标记已覆写为 {marker['status']}（旧 PASS 失效）")
    return emit(res, args.json)


def cmd_ticket_accept(args):
    """Serial-ticket acceptance: mark pass only when decision-consistency holds.

    Task-graph changes should use ``task-done``; this command covers the serial
    path where ``task-done`` returns NOT EVALUATED.
    """
    ticket = args.ticket
    res = build_res(f"ticket-accept-{ticket}")
    change_dir = os.path.abspath(args.change_dir)
    if not os.path.isdir(change_dir):
        res.add(False, f"change 目录不存在：{change_dir}")
        return emit(res, args.json)
    graph_path = os.path.join(change_dir, "task-graph.json")
    if os.path.isfile(graph_path):
        res.ne("存在 task-graph.json ⇒ 请用 task-done（本命令仅用于串行票）")
        return emit(res, args.json)
    artifact = getattr(args, "artifact", None) or ""
    extra = []
    if artifact:
        path = artifact if os.path.isabs(artifact) else os.path.join(change_dir, artifact)
        if not os.path.isfile(path):
            res.add(False, f"票产物不存在：{path}")
            return emit(res, args.json)
        extra.append(path)
    _decision_consistency_gate(
        change_dir, res, extra_paths=extra or None, ticket_id=ticket)
    marker = _write_accept_marker(
        change_dir, kind="ticket-accept", item_id=ticket, status=res.status,
        artifact=artifact or None,
        lines=[ln for ln in res.lines if "decision-consistency" in ln][-8:])
    if res.status == C.PASS:
        res.note(f"串行票 {ticket} 验收通过（decision-consistency）")
    else:
        res.note(
            f"串行票 {ticket} 验收未通过；标记已覆写为 {marker['status']} "
            f"（旧 PASS 不得继续生效）")
    return emit(res, args.json)


def _run_merge_tests(change_dir, graph, repo):
    cmds = []
    for task in graph.get("tasks", []):
        cmd = task.get("test_command")
        if cmd and cmd not in cmds:
            cmds.append(cmd)
    if not cmds:
        return None, "任务未声明 test_command"
    log_path = os.path.join(flow_dir(change_dir), "merge-tests.log")
    lines = []
    failed = []
    for cmd in cmds:
        proc = subprocess.run(cmd, shell=True, cwd=repo, capture_output=True, text=True)
        lines.append(f"$ {cmd}\nexit={proc.returncode}\n{proc.stdout}{proc.stderr}")
        if proc.returncode != 0:
            failed.append(cmd)
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n\n".join(lines) + "\n")
    return {"commands": cmds, "failed": failed, "log": log_path}, None


def cmd_merge(args):
    res = build_res("merge")
    _requirement_gate(os.path.abspath(args.change_dir), "3", res)
    change_dir = os.path.abspath(args.change_dir)
    graph, workpad, err = _graph_and_workpad(change_dir)
    if err:
        res.ne(f"{err} ⇒ 串行 ticket 模式；merge 不适用")
        return emit(res, args.json)
    tasks = graph.get("tasks", [])
    not_done = [t.get("task_id") for t in tasks if t.get("status") != "done"]
    if not_done:
        res.skip(f"仍有任务未完成：{not_done} ⇒ 不得合并")
        return emit(res, args.json)
    tres = TG.validate_graph(WORKFLOW_ROOT, graph, workpad, "done",
                             repo_root=args.repo or default_repo(change_dir))
    if tres.status != C.PASS:
        for line in tres.lines:
            if line.strip().startswith("✗"):
                res.add(False, f"完成态/整体审查: {line.strip('  ✗')}")
    repo = args.repo or default_repo(change_dir)
    if not os.path.isdir(repo):
        res.ne(f"目标仓不存在：{repo} ⇒ 无法重跑受影响测试")
        return emit(res, args.json)
    if res.status == C.PASS:
        tests, terr = _run_merge_tests(change_dir, graph, repo)
        if terr:
            res.ne(terr)
        elif tests["failed"]:
            res.add(False, f"受影响测试失败：{tests['failed']}（见 {tests['log']}）")
        else:
            res.note(f"受影响测试通过：{tests['commands']}（日志 {tests['log']}）")
    if res.status == C.PASS:
        write_json(os.path.join(flow_dir(change_dir), "merge.json"),
                   {"status": "PASS", "repo": repo, "generated_at": now()})
    return emit(res, args.json)


def _acceptance_closure_enforced(change_dir):
    """Hard-block on done when opted in (explicit ledger or yaml flag).

    Matrix-only legacy changes still get a short report via accept-coverage, but
    ``done`` does not fail them until they opt in — avoids breaking historical
    changes that never recorded criterion×evidence ledgers.
    """
    if os.path.isfile(os.path.join(change_dir, FLOW_DIR, "acceptance-criteria.json")):
        return True
    yaml_path = os.path.join(change_dir, ".openspec.yaml")
    if not os.path.isfile(yaml_path):
        return False
    try:
        text = open(yaml_path, encoding="utf-8").read()
    except OSError:
        return False
    return bool(re.search(
        r"(?m)^\s*acceptance_closure\s*:\s*true\s*(?:#.*)?$", text))


def _acceptance_closure_gate(change_dir, res, *, enforce=None):
    """Run acceptance-closure; optionally block done on gaps.

    Same engine as ``accept-coverage`` / ``acceptance_ctl check``.
    Empty criteria ⇒ note only. When ``enforce`` is None, derive from opt-in.
    """
    try:
        from wf import acceptance_closure as AC
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"acceptance-closure import failed: {type(exc).__name__}: {exc}")
        return
    criteria = AC.load_criteria(change_dir)
    if not criteria:
        res.note("acceptance-closure: N/A（无已确认验收标准可核对）")
        return
    report = AC.run_closure(change_dir, persist=True)
    evaluation = report["evaluation"]
    if enforce is None:
        enforce = _acceptance_closure_enforced(change_dir)
    art = {
        "overall": evaluation["overall"],
        "summary": evaluation["summary"],
        "blockers": evaluation["blockers"],
        "rework_open": report["gaps"]["open_count"],
        "short": report["short"],
        "enforced": enforce,
    }
    if evaluation.get("bind_attempt"):
        art["bind_attempt"] = evaluation["bind_attempt"]
        art["bind_attempt_overlaid"] = evaluation.get("bind_attempt_overlaid") or []
    res.details["acceptance_closure"] = art
    for line in report["short"].splitlines():
        if line.startswith("blockers:") or line.startswith("  -") \
                or line.startswith("acceptance-closure:") \
                or line.startswith("summary ") \
                or line.startswith("rework_") \
                or line.startswith("next:"):
            res.note(line)
    if not enforce:
        res.note("acceptance-closure: advisory（未 opt-in；不阻断 done）")
        return
    if AC.overall_blocks_done(evaluation):
        blockers = ", ".join(evaluation["blockers"]) or "(see matrix)"
        if evaluation["overall"] == AC.STATUS_FAIL:
            res.add(False, f"acceptance-closure FAIL blockers={blockers}")
        else:
            res.ne(f"acceptance-closure NOT EVALUATED blockers={blockers}")


def cmd_accept_coverage(args):
    """Formal acceptance-coverage check (always enforced when criteria exist)."""
    res = build_res("accept-coverage")
    change_dir = os.path.abspath(args.change_dir)
    if not os.path.isdir(change_dir):
        res.add(False, f"change 目录不存在：{change_dir}")
        return emit(res, args.json)
    # accept-coverage is the dedicated formal check: always enforce.
    _acceptance_closure_gate(change_dir, res, enforce=True)
    return emit(res, args.json)


def cmd_done(args):
    res = build_res("done")
    _requirement_gate(os.path.abspath(args.change_dir), "4", res)
    change_dir = os.path.abspath(args.change_dir)
    route_path = os.path.join(change_dir, FLOW_DIR, "route.json")
    if not os.path.isfile(route_path):
        res.add(False, "缺 .flow/route.json ⇒ 先运行 flow_gate.py start")
        return emit(res, args.json)
    risk_res = RP.check_change(change_dir, WORKFLOW_ROOT, "done")
    for line in risk_res.lines:
        if line.strip().startswith("✗"):
            res.add(False, f"风险/完成态: {line.strip('  ✗')}")
    if risk_res.status == C.PASS:
        _apply_baseline(res, change_dir, archived=False)
    profile = getattr(args, "profile", None) or "full"
    rules, err = load_rules(change_dir, "4", profile=profile)
    if err:
        res.add(False, err)
    else:
        res.note(
            f"规则包已加载：{rules['loaded']}；profile={rules.get('profile')} "
            f"；{rules['tokens']} tokens（{rules['method']}）")
        if _phase_zero_context_ready(change_dir, res):
            _phase_project_context(change_dir, args.repo or default_repo(change_dir), "4", res)
    graph_path = os.path.join(change_dir, "task-graph.json")
    if os.path.isfile(graph_path):
        merge_rc = cmd_merge(argparse.Namespace(change_dir=change_dir, repo=args.repo, json=False))
        if merge_rc == 1:
            res.add(False, "任务图汇合/测试门禁 FAIL")
        elif merge_rc == 2:
            res.ne("任务图汇合/测试门禁 NOT EVALUATED（未完成/测试未执行）")
    decision_ok, decision = _decision_check(change_dir, "5")
    if not decision_ok:
        res.add(False, "人工决策门禁: " + _decision_reason(decision))
    # Public completion gate: criterion × evidence closure (S1–S7 engine).
    _acceptance_closure_gate(change_dir, res)
    return emit(res, args.json)


def _refresh_project_knowledge(target):
    """Phase 5: refresh project/architecture/asset knowledge after archive."""
    from wf import project_discovery as PD
    from wf import architecture_profiler as AP
    from wf import code_assets as CA
    PD.write_profile(target, WORKFLOW_ROOT)
    AP.write_profile(target, WORKFLOW_ROOT)
    os.makedirs(os.path.join(target, ".openspec"), exist_ok=True)
    assets = CA.discover(target, WORKFLOW_ROOT)
    with open(os.path.join(target, ".openspec", "code-assets.json"), "w", encoding="utf-8") as fh:
        json.dump(assets, fh, ensure_ascii=False, indent=2)
    return {"assets": len(assets.get("assets", []))}


def _g5_hash(change_dir):
    try:
        target = default_repo(change_dir)
        name = os.path.basename(os.path.normpath(change_dir))
        rels = V.gate_files(V.load_gate_paths(WORKFLOW_ROOT), "G5", name, target)
        return V.aggregate(rels, target) if rels else ""
    except Exception:  # noqa: BLE001
        return ""


def _release_approval(change_dir, g5_hash, res):
    """G5 needs a real L3 release_irreversible decision bound to the G5 hash."""
    try:
        from wf import capabilities as _CAP
        if not _CAP.resolve(change_dir).get("decision_gate", {}).get("enabled", True):
            res.note("归档批准: N/A（decision gate disabled）")
            return
        store_dir = os.path.join(change_dir, ".decisions")
        config = os.path.join(change_dir, FLOW_DIR, "decision-gate.json")
        if not os.path.isdir(store_dir) and not os.path.isfile(config):
            res.note("归档批准: N/A（无 decision store/config）")
            return
        from wf.decision.store import DecisionStore
        from wf.decision.model import APPROVED_STATUSES
        from wf.decision.policy import DecisionPolicy
        policy = DecisionPolicy()
        for record in DecisionStore(store_dir).list():
            if (record.decision_type != "release_irreversible"
                    or record.status not in APPROVED_STATUSES
                    or record.decision_level != "L3"):
                continue
            response = record.latest_response() or {}
            trust = response.get("trust") or response.get("source") or "none"
            if not policy.trust_ok("L3", trust,
                                   identity_verified=bool(response.get("identity_verified"))):
                continue
            if g5_hash not in (record.gate_hash, record.input_hash):
                continue
            res.note(f"归档批准: {record.decision_id} 绑定 G5 {g5_hash}")
            return
        res.add(False, f"G5 缺 release_irreversible 真实批准（需绑定 {g5_hash}）")
    except Exception as exc:  # noqa: BLE001
        res.add(False, f"G5 批准校验失败: {type(exc).__name__}: {exc}")


def cmd_archived(args):
    res = build_res("archived")
    _requirement_gate(os.path.abspath(args.change_dir), "5", res)
    change_dir = os.path.abspath(args.change_dir)
    if not os.path.isfile(os.path.join(change_dir, FLOW_DIR, "route.json")):
        res.add(False, "缺 .flow/route.json ⇒ 先运行 flow_gate.py start")
        return emit(res, args.json)
    risk_res = RP.check_change(change_dir, WORKFLOW_ROOT, "archived")
    for line in risk_res.lines:
        if line.strip().startswith("✗"):
            res.add(False, f"归档态: {line.strip('  ✗')}")
    if risk_res.status == C.PASS:
        _apply_baseline(res, change_dir, archived=True)
        _release_approval(change_dir, _g5_hash(change_dir), res)
    profile = getattr(args, "profile", None) or "full"
    rules, err = load_rules(change_dir, "5", profile=profile)
    if err:
        res.add(False, err)
    else:
        res.note(
            f"规则包已加载：{rules['loaded']}；profile={rules.get('profile')} "
            f"；{rules['tokens']} tokens（{rules['method']}）")
    target = getattr(args, "repo", "") or default_repo(change_dir)
    try:
        info = _refresh_project_knowledge(target)
        res.note(f"项目知识已刷新（Phase 5）：assets={info['assets']}")
    except Exception as exc:  # noqa: BLE001
        res.note(f"项目知识刷新: DEGRADED（{type(exc).__name__}）")
    if not err and _phase_zero_context_ready(change_dir, res):
        _phase_project_context(change_dir, target, "5", res)
    return emit(res, args.json)


def cmd_status(args):
    change_dir = os.path.abspath(args.change_dir)
    route_path = os.path.join(change_dir, FLOW_DIR, "route.json")
    payload = {"change": os.path.basename(change_dir), "route": None, "loads": [], "graph": None}
    if os.path.isfile(route_path):
        payload["route"] = C.load_json(route_path)
    flow = os.path.join(change_dir, FLOW_DIR)
    if os.path.isdir(flow):
        payload["loads"] = sorted(f for f in os.listdir(flow) if f.startswith("load-phase-"))
    graph_path = os.path.join(change_dir, "task-graph.json")
    if os.path.isfile(graph_path):
        payload["graph"] = TG.overall_status(C.load_json(graph_path))
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"change={payload['change']}")
        if payload["route"]:
            print(f"tier={payload['route']['tier']} gates={payload['route']['required_gates']}")
        print(f"rule packs loaded: {payload['loads'] or '（无）'}")
        if payload["graph"]:
            print(f"task graph: {payload['graph']}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="阶段入口门禁")
    sub = ap.add_subparsers(dest="cmd", required=True)
    def _add_profile(parser):
        parser.add_argument(
            "--profile", choices=["full", "slim"], default="full",
            help="规则包 profile；默认 full（兼容既有调用）。/sdd 正常路径须显式传 slim。")
        parser.add_argument(
            "--action", default=None,
            help="当前动作（interview/design/qc/implement/diagnose/review/archive）；"
                 "默认按 phase 映射。Phase 3 诊断用 diagnose。")

    p = sub.add_parser("start")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--phase", default="0")
    _add_profile(p)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("phase")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--phase", required=True)
    p.add_argument("--repo", default="")
    _add_profile(p)
    p.add_argument("--json", action="store_true")
    for name in ("dispatch", "task-done"):
        p = sub.add_parser(name)
        p.add_argument("--change-dir", required=True)
        p.add_argument("--task", required=True)
        p.add_argument("--repo", default="")
        p.add_argument("--json", action="store_true")
    p = sub.add_parser("ticket-accept")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--ticket", required=True, help="串行票 ID（如 T01 / parity-core）")
    p.add_argument("--artifact", default="",
                   help="可选：含 decision_refs 的票产物相对/绝对路径")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("merge")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--repo", default="")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("accept-coverage")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("done")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--repo", default="")
    _add_profile(p)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("archived")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--repo", default="")
    _add_profile(p)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("status")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    dispatch = {"start": cmd_start, "phase": cmd_phase, "dispatch": cmd_dispatch,
                "task-done": cmd_task_done, "ticket-accept": cmd_ticket_accept,
                "merge": cmd_merge, "accept-coverage": cmd_accept_coverage,
                "done": cmd_done,
                "archived": cmd_archived, "status": cmd_status}
    return dispatch[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
