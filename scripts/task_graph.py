#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多 Agent 任务图：DAG、写集冲突、三种协作模式、双重评审与交接形状核对。

用法：
    python3 scripts/task_graph.py validate --file openspec/changes/<name>/task-graph.json \
        [--workpad openspec/changes/<name>/workpad.md] [--stage plan|done] [--json]
    python3 scripts/task_graph.py next --file <graph.json> [--json]
    python3 scripts/task_graph.py status --file <graph.json> [--json]
    python3 scripts/task_graph.py handoff --file <handoff.md> [--json]
    python3 scripts/task_graph.py selftest

协议与字段语义见 docs/ext/multi-agent-tasks.md；字段声明见 openspec/ext/task-graph.schema.json。
唯一状态源仍是 workpad：任务图是计划/协作记录，不得成为第二状态源。

退出码：0 = PASS；1 = FAIL；2 = 参数/配置错误。
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ext_common as C  # noqa: E402

STATUSES = ["pending", "ready", "running", "blocked", "review", "done"]
TRANSITIONS = {
    "": {"pending"},
    "pending": {"ready", "blocked"},
    "ready": {"running", "blocked", "pending"},
    "running": {"review", "blocked", "done"},
    "blocked": {"ready", "running", "pending"},
    "review": {"done", "running", "blocked"},
    "done": set(),
}
VERDICTS = {"pass", "return", "not_evaluated"}
SEVERITIES = {"P0", "P1", "P2", "P3"}
REVIEW_STATUS = {"open", "fixed", "waived"}
DIFF_RE = re.compile(r"^[0-9a-f]{40}$|^[0-9a-f]{64}$")
VERSION_RE = re.compile(r"^(sha256:|revision:|[0-9a-f]{7,64}$|[A-Za-z0-9._-]{6,})")


def load(root, path):
    if path and os.path.isfile(path):
        return C.load_json(path), None
    return None, f"任务图不存在：{path}"


def experts(root):
    base = os.path.join(root, ".opencode", "agents")
    if not os.path.isdir(base):
        return set()
    return {fn[:-3] for fn in os.listdir(base) if fn.endswith(".md")}


def _nonempty_str(v, min_len=1):
    return isinstance(v, str) and len(v.strip()) >= min_len


def _placeholder(v):
    return C.is_placeholder(v if isinstance(v, str) else "")


def _prefix(pattern: str):
    return re.split(r"[*?\[]", pattern or "")[0].rstrip("/")


def write_sets_conflict(a, b):
    """保守判定：任一方向前缀包含，或 glob 与另一侧字面匹配。宁可误报，不放过重叠。"""
    pa, pb = _prefix(a), _prefix(b)
    if not pa or not pb:
        return True
    if pa == pb or pa.startswith(pb + "/") or pb.startswith(pa + "/"):
        return True
    if C.path_matches(a, b) or C.path_matches(b, a):
        return True
    return False


def find_cycle(tasks_by_id):
    color = {k: 0 for k in tasks_by_id}

    def dfs(node, stack):
        color[node] = 1
        for dep in tasks_by_id[node].get("depends_on", []):
            if dep not in tasks_by_id:
                continue
            if color[dep] == 1:
                return stack + [node, dep]
            if color[dep] == 0:
                got = dfs(dep, stack + [node])
                if got:
                    return got
        color[node] = 2
        return None

    for node in tasks_by_id:
        if color[node] == 0:
            got = dfs(node, [])
            if got:
                return got
    return None


def ancestors(tasks_by_id, task_id):
    out = set()
    stack = list(tasks_by_id[task_id].get("depends_on", []))
    while stack:
        cur = stack.pop()
        if cur in out:
            continue
        out.add(cur)
        stack.extend(tasks_by_id.get(cur, {}).get("depends_on", []))
    return out


def evidence_ok(path, root, change_dir):
    candidates = [path]
    if not os.path.isabs(path):
        candidates = [os.path.join(change_dir, path), os.path.join(root, path)]
    for cand in candidates:
        if os.path.isfile(cand):
            text = C.read_text(cand)
            if C.na_reason(text):
                return False, f"证据是 N/A：{path}"
            if re.search(r"(?im)^\s*(?:\$\s*)?(?:exit|EXIT)\s*[:=]\s*0\s*$", text) \
                    or re.search(r"Tests run:.*Failures: 0", text) or re.search(r"(?m)^\s*OK\s*$", text):
                return True, f"证据含执行结果：{path}"
            return False, f"证据缺 exit=0 / 测试通过记录：{path}"
    return False, f"证据文件不存在：{path}"


def validate_review_axis(axis, owner, fix_authorized, label, res, stage):
    if not isinstance(axis, dict):
        res.add(False, f"{label}: 缺评审轴")
        return False
    ok = True
    for field in ("reviewer", "verdict", "diff_sha", "findings", "basis"):
        if field not in axis:
            res.add(False, f"{label}: 缺字段 {field}")
            ok = False
    reviewer = (axis.get("reviewer") or "").strip()
    if reviewer and reviewer == owner and not fix_authorized:
        res.add(False, f"{label}: 评审者与实现者相同（{owner}）且未声明 fix_authorized ⇒ 违反 Maker≠Checker")
        ok = False
    verdict = axis.get("verdict")
    if verdict not in VERDICTS:
        res.add(False, f"{label}: verdict 越域 {verdict!r}")
        ok = False
    diff_sha = (axis.get("diff_sha") or "").strip()
    if diff_sha.upper().startswith("NOT EVALUATED"):
        if not _nonempty_str(axis.get("not_evaluated_reason"), 8):
            res.add(False, f"{label}: NOT EVALUATED 缺理由")
            ok = False
    elif not DIFF_RE.match(diff_sha):
        res.add(False, f"{label}: diff_sha 非法（需 40/64 hex 或 NOT EVALUATED）")
        ok = False
    if not _nonempty_str(axis.get("basis"), 8):
        res.add(False, f"{label}: basis 过短（需可复核依据）")
        ok = False
    findings = axis.get("findings")
    if not isinstance(findings, list):
        res.add(False, f"{label}: findings 非数组")
        return False
    open_blocking = 0
    for f in findings:
        for field in ("id", "severity", "location", "status", "note"):
            if field not in f:
                res.add(False, f"{label}: finding 缺字段 {field}")
                ok = False
        if f.get("severity") not in SEVERITIES:
            res.add(False, f"{label}: finding 严重度越域 {f.get('severity')!r}")
            ok = False
        if f.get("status") not in REVIEW_STATUS:
            res.add(False, f"{label}: finding 状态越域 {f.get('status')!r}")
            ok = False
        if f.get("status") == "open" and f.get("severity") in ("P0", "P1"):
            open_blocking += 1
    if verdict == "pass" and open_blocking:
        res.add(False, f"{label}: verdict=pass 但仍 {open_blocking} 条 P0/P1 open")
        ok = False
    if stage == "done" and verdict != "pass":
        res.add(False, f"{label}: 完成态评审必须 pass（当前 {verdict}）")
        ok = False
    return ok


def _output_exists(base, rel):
    cand = rel if os.path.isabs(rel) else os.path.join(base, rel)
    if any(ch in rel for ch in "*?["):
        return bool(glob.glob(cand, recursive=True))
    return os.path.exists(cand)


def validate_graph(root, graph, workpad_path, stage, res=None, repo_root=None):
    res = res or C.Result("task-graph")
    out_base = repo_root or root
    if not isinstance(graph, dict):
        res.add(False, "任务图不是对象")
        return res
    for field in ("version", "change", "authority", "collaboration", "tasks"):
        res.add(field in graph, f"顶层字段 {field} 存在" if field in graph else f"缺顶层字段 {field}")
    if graph.get("version") != 1:
        res.add(False, f"version 必须为 1（当前 {graph.get('version')!r}）")
    if graph.get("authority") != "workpad":
        res.add(False, "authority 必须为 workpad（唯一状态源）")

    collab = graph.get("collaboration") or {}
    mode = collab.get("mode")
    if mode not in ("serial", "read_only_parallel", "isolated_parallel"):
        res.add(False, f"协作模式非法：{mode!r}")
    if not _nonempty_str(collab.get("rationale"), 8):
        res.add(False, "协作模式缺 rationale（≥8 字）")
    supports = collab.get("platform_supports_parallel")
    if not isinstance(supports, bool):
        res.add(False, "platform_supports_parallel 必须是布尔值")
    if mode != "serial" and supports is False:
        res.add(False, f"宿主不支持并行却声明 {mode} ⇒ 必须降级为 serial，不得伪造并行")

    tasks = graph.get("tasks") or []
    if not isinstance(tasks, list) or not tasks:
        res.add(False, "tasks 为空")
        return res

    by_id = {}
    allowed_owners = experts(root)
    for i, task in enumerate(tasks):
        tid = task.get("task_id") or f"#{i}"
        if not re.fullmatch(r"T[0-9]{2,3}", tid):
            res.add(False, f"{tid}: task_id 形状非法（T01…）")
        if tid in by_id:
            res.add(False, f"{tid}: task_id 重复")
        by_id[tid] = task
        for field in ("title", "goal", "scope", "test_command"):
            res.add(_nonempty_str(task.get(field), 3), f"{tid}: {field} 非空"
                    if _nonempty_str(task.get(field), 3) else f"{tid}: {field} 缺失/过短")
        for field in ("inputs", "outputs", "acceptance", "depends_on", "write_set", "expected_evidence"):
            if not isinstance(task.get(field), list):
                res.add(False, f"{tid}: {field} 必须是数组")
        owner = (task.get("owner") or "").strip()
        if allowed_owners and owner not in allowed_owners:
            res.add(False, f"{tid}: owner 不在专家清单：{owner!r}")
        for inp in task.get("inputs", []):
            if not isinstance(inp, dict) or not _nonempty_str(inp.get("artifact"), 1):
                res.add(False, f"{tid}: input 缺 artifact")
            elif not VERSION_RE.match(str(inp.get("version", ""))):
                res.add(False, f"{tid}: input {inp.get('artifact')} 版本非法/缺失")
        for acc in task.get("acceptance", []):
            if not _nonempty_str(acc, 4):
                res.add(False, f"{tid}: acceptance 过短：{acc!r}")
        status = task.get("status")
        if status not in STATUSES:
            res.add(False, f"{tid}: status 越域 {status!r}")
        tcollab = task.get("collaboration", "serial")
        if tcollab not in ("serial", "read_only_parallel", "isolated_parallel"):
            res.add(False, f"{tid}: collaboration 越域 {tcollab!r}")
        if mode == "serial" and tcollab != "serial":
            res.add(False, f"{tid}: 全局 serial 模式下任务不得声明 {tcollab}")
        if tcollab == "read_only_parallel" and task.get("write_set"):
            res.add(False, f"{tid}: 只读调研并行任务不得声明 write_set")
        if tcollab == "isolated_parallel":
            res.add(bool(task.get("worktree")), f"{tid}: 隔离代码并行必须声明 worktree"
                    if not task.get("worktree") else f"{tid}: worktree 已声明")

        # 状态日志
        log = task.get("status_log") or []
        if not isinstance(log, list) or not log:
            res.add(False, f"{tid}: 缺 status_log（状态变更必须可追溯）")
        else:
            prev = ""
            chain_ok = True
            for entry in log:
                for field in ("at", "from", "to", "reason"):
                    if field not in entry:
                        res.add(False, f"{tid}: status_log 缺 {field}")
                        chain_ok = False
                frm, to = entry.get("from"), entry.get("to")
                if frm != prev:
                    res.add(False, f"{tid}: status_log 链断裂（期望 from={prev!r}，实际 {frm!r}）")
                    chain_ok = False
                if to not in STATUSES or to not in TRANSITIONS.get(prev, set()):
                    res.add(False, f"{tid}: 非法状态迁移 {prev!r} → {to!r}")
                    chain_ok = False
                if not _nonempty_str(entry.get("reason"), 2):
                    res.add(False, f"{tid}: 状态迁移缺理由")
                    chain_ok = False
                prev = to
            if chain_ok and prev != status:
                res.add(False, f"{tid}: status_log 末态 {prev!r} ≠ status {status!r}")

        if status == "blocked":
            brief = task.get("blocked_brief") or {}
            for key in ("missing", "why_blocks", "human_action"):
                res.add(_nonempty_str(brief.get(key), 4), f"{tid}: blocked 三段式缺 {key}"
                        if not _nonempty_str(brief.get(key), 4) else f"{tid}: blocked 三段式 {key} 已填")
            res.add(_nonempty_str(task.get("blocked_reason"), 4), f"{tid}: blocked_reason 非空")

        if status == "done":
            res.add(bool(task.get("outputs")),
                    f"{tid}: done outputs 非空" if task.get("outputs") else f"{tid}: done 但 outputs 为空")
            handoff = task.get("handoff") or {}
            for key in ("artifact", "open_items", "blockers"):
                present = key in handoff
                res.add(present, f"{tid}: handoff.{key} 存在" if present
                        else f"{tid}: done 缺 handoff.{key}")
            if handoff.get("artifact"):
                hp = handoff["artifact"]
                cand = hp if os.path.isabs(hp) else os.path.join(os.path.dirname(workpad_path or "."), hp)
                res.add(os.path.isfile(cand), f"{tid}: handoff 产物存在：{hp}"
                        if os.path.isfile(cand) else f"{tid}: handoff 产物不存在：{hp}")
            for out in task.get("outputs", []):
                ok = _output_exists(out_base, out)
                res.add(ok, f"{tid}: 输出存在：{out}" if ok else f"{tid}: 输出不存在：{out}（repo_root={out_base}）")
            if stage == "done":
                change_dir = os.path.dirname(os.path.abspath(workpad_path)) if workpad_path else "."
                for ev in task.get("expected_evidence", []):
                    ok, msg = evidence_ok(ev, root, change_dir)
                    res.add(ok, f"{tid}: {msg}")
                review = task.get("review") or {}
                validate_review_axis(review.get("spec"), owner, review.get("fix_authorized"),
                                     f"{tid} Spec 轴", res, stage)
                validate_review_axis(review.get("quality"), owner, review.get("fix_authorized"),
                                     f"{tid} Quality 轴", res, stage)
                if not workpad_path or not os.path.isfile(workpad_path):
                    res.add(False, f"{tid}: 缺 workpad ⇒ 无法核对唯一状态源")
                else:
                    pad = C.read_text(workpad_path)
                    res.add(tid in pad, f"{tid}: workpad 含该任务进度记录"
                            if tid in pad else f"{tid}: done 但 workpad 无对应进度记录")

    # 依赖存在 / 无环 / ready 规则
    for tid, task in by_id.items():
        for dep in task.get("depends_on", []):
            res.add(dep in by_id, f"{tid}: 依赖存在 {dep}" if dep in by_id else f"{tid}: 依赖不存在 {dep}")
            res.add(dep != tid, f"{tid}: 不得依赖自身")
    cycle = find_cycle(by_id)
    res.add(cycle is None, f"依赖无环" if cycle is None else f"依赖有环：{' → '.join(cycle or [])}")
    for tid, task in by_id.items():
        if task.get("status") == "ready":
            unmet = [d for d in task.get("depends_on", []) if by_id.get(d, {}).get("status") != "done"]
            res.add(not unmet, f"{tid}: ready 时依赖已全部 done" if not unmet
                    else f"{tid}: 依赖未完成却标 ready：{unmet}")

    # 并行写集冲突（保守）
    run_states = {"ready", "running", "review"}
    ids = list(by_id)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = by_id[ids[i]], by_id[ids[j]]
            if a.get("status") not in run_states or b.get("status") not in run_states:
                continue
            if (a.get("collaboration") != "isolated_parallel"
                    and b.get("collaboration") != "isolated_parallel"):
                continue
            related = ids[j] in ancestors(by_id, ids[i]) or ids[i] in ancestors(by_id, ids[j])
            if related:
                continue
            for wa in a.get("write_set", []) or []:
                for wb in b.get("write_set", []) or []:
                    if write_sets_conflict(wa, wb):
                        res.add(False, f"{a['task_id']} 与 {b['task_id']} 并行写集冲突：{wa} ↔ {wb}")
                        break

    # 隔离并行：不得同时跑串行写任务（否则等价于伪并行/共享写）
    if mode == "isolated_parallel":
        iso_running = [t["task_id"] for t in tasks
                       if t.get("status") in ("running", "review")
                       and t.get("collaboration") == "isolated_parallel"]
        serial_running = [t["task_id"] for t in tasks
                          if t.get("status") in ("running", "review")
                          and t.get("collaboration") != "isolated_parallel"]
        if iso_running and serial_running:
            res.add(False, f"隔离并行模式下不得同时运行串行写任务：isolated={iso_running} serial={serial_running}")

    # 串行：同时 running/review 至多一个写任务
    if mode in ("serial", "read_only_parallel"):
        writing = [t["task_id"] for t in tasks
                   if t.get("status") in ("running", "review")
                   and t.get("collaboration") != "read_only_parallel"]
        res.add(len(writing) <= 1, f"串行/只读并行：同时写任务 ≤1" if len(writing) <= 1
                else f"同时存在多个写任务：{writing}")

    # 整体集成审查
    done = [t for t in tasks if t.get("status") == "done"]
    if tasks and len(done) == len(tasks):
        integ = graph.get("integration_review") or {}
        if not integ:
            res.add(False, "全部任务完成但缺 integration_review（整体审查）")
        else:
            for field in ("reviewer", "verdict", "scope", "cross_task_checks", "findings", "basis"):
                res.add(field in integ, f"integration_review 含 {field}")
            if integ.get("verdict") not in VERDICTS:
                res.add(False, f"integration_review verdict 越域 {integ.get('verdict')!r}")
            if integ.get("verdict") == "not_evaluated":
                if not _nonempty_str(integ.get("not_evaluated_reason"), 8):
                    res.add(False, "integration_review NOT EVALUATED 缺理由")
                elif stage == "done":
                    res.add(False, "整体审查 NOT EVALUATED ⇒ 不得宣称多 Agent 交付完成")
            elif stage == "done" and integ.get("verdict") != "pass":
                res.add(False, f"整体审查未通过（{integ.get('verdict')}）⇒ 不得完成")
            if not _nonempty_str(integ.get("basis"), 8):
                res.add(False, "integration_review basis 过短")
            res.note(f"整体审查 verdict={integ.get('verdict')}")
    return res


def overall_status(graph):
    tasks = graph.get("tasks") or []
    if any(t.get("status") == "blocked" for t in tasks):
        return "BLOCKED"
    if not tasks:
        return "NOT EVALUATED"
    if all(t.get("status") == "done" for t in tasks):
        integ = graph.get("integration_review") or {}
        if integ.get("verdict") == "pass":
            return "PASS"
        return "NOT EVALUATED"
    return "IN PROGRESS"


def ready_tasks(graph):
    tasks = graph.get("tasks") or []
    done = {t["task_id"] for t in tasks if t.get("status") == "done"}
    out = []
    for t in tasks:
        if t.get("status") in ("pending", "ready") and all(d in done for d in t.get("depends_on", [])):
            out.append(t)
    if (graph.get("collaboration") or {}).get("mode") == "serial":
        out = out[:1]
    return out


HANDOFF_SECTIONS = [
    ("输入版本", r"输入版本"),
    ("已完成", r"##\s*1\.\s*已完成"),
    ("修改文件", r"##\s*2\.\s*修改文件"),
    ("测试命令与结果", r"##\s*3\.\s*测试命令与结果"),
    ("未决项", r"##\s*4\.\s*未决项"),
    ("阻塞项", r"##\s*5\.\s*阻塞项"),
    ("下一步", r"##\s*6\.\s*下一步"),
    ("产物位置", r"##\s*7\.\s*产物位置"),
]


def check_handoff(path):
    res = C.Result(f"handoff（{os.path.basename(path)}）")
    if not os.path.isfile(path):
        res.add(False, "交接文件不存在")
        return res
    text = C.read_text(path)
    for label, pattern in HANDOFF_SECTIONS:
        m = re.search(pattern, text)
        res.add(bool(m), f"含节：{label}" if m else f"缺节：{label}")
    for section, pattern in (("未决项", r"##\s*4\.\s*未决项(.*?)(?=\n##\s|\Z)"),
                             ("阻塞项", r"##\s*5\.\s*阻塞项(.*?)(?=\n##\s|\Z)")):
        m = re.search(pattern, text, re.S)
        body = (m.group(1) if m else "").strip()
        res.add(bool(body.strip("- \n\t")) or "无" in body, f"{section}已声明（无 / 逐条）")
    if "exit=0" not in text and "NOT EVALUATED" not in text:
        res.add(False, "测试结果节缺 exit=0 或 NOT EVALUATED 声明")
    return res


def _graph(overrides=None):
    base = {
        "version": 1,
        "change": "tmp",
        "authority": "workpad",
        "collaboration": {"mode": "serial", "rationale": "共享文件，无法证明写集不重叠。",
                          "platform_supports_parallel": False},
        "tasks": [
            {
                "task_id": "T01", "title": "实现 A", "goal": "交付 A 的可运行实现",
                "scope": "只改 a/", "inputs": [{"artifact": "contract.md", "version": "revision:abcdef123456"}],
                "outputs": ["a/x.py"], "acceptance": ["A 用例通过"],
                "owner": "engineering-backend-architect", "depends_on": [],
                "write_set": ["a/"], "test_command": "python3 -m unittest",
                "expected_evidence": ["evidence/T01.md"], "collaboration": "serial",
                "status": "pending",
                "status_log": [{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"}],
            }
        ],
    }
    if overrides:
        base.update(overrides)
    return base


def selftest(root):
    ok = True

    def case(label, expected, graph, stage="plan", workpad=None):
        nonlocal ok
        res = validate_graph(root, graph, workpad, stage)
        got = "pass" if res.status == C.PASS else "fail"
        good = got == expected
        ok = ok and good
        print(("✅" if good else "❌") + f" {label}（期望 {expected}，实际 {got}）")
        if not good:
            res.print()

    good = _graph()
    case("单任务串行 pending → PASS", "pass", good)

    cyc = _graph()
    cyc["tasks"].append(dict(cyc["tasks"][0], task_id="T02", depends_on=["T01"]))
    cyc["tasks"][0] = dict(cyc["tasks"][0], depends_on=["T02"])
    case("循环依赖 → FAIL", "fail", cyc)

    ready = _graph()
    ready["tasks"][0] = dict(ready["tasks"][0], status="running",
                             status_log=[{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
                                         {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "running", "reason": "开工"}])
    ready["tasks"].append(dict(_graph()["tasks"][0], task_id="T02", depends_on=["T01"],
                              status="ready",
                              status_log=[{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
                                          {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "ready", "reason": "排队"}]))
    case("依赖未完成却标 ready → FAIL", "fail", ready)

    par = _graph()
    par["collaboration"] = {"mode": "isolated_parallel", "rationale": "写集互不重叠且契约清楚。",
                            "platform_supports_parallel": True}
    t1 = dict(par["tasks"][0], status="running", collaboration="isolated_parallel", worktree="../wt-T01",
              status_log=[{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
                          {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "running", "reason": "开工"}])
    t2 = dict(par["tasks"][0], task_id="T02", status="running", collaboration="isolated_parallel",
              worktree="../wt-T02", write_set=["a/sub/"],
              status_log=[{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
                          {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "running", "reason": "开工"}])
    par["tasks"] = [t1, t2]
    case("隔离并行写集重叠 → FAIL", "fail", par)

    par2 = _graph()
    par2["collaboration"] = {"mode": "isolated_parallel", "rationale": "写集互不重叠且契约清楚。",
                             "platform_supports_parallel": False}
    par2["tasks"] = [t1, dict(t2, write_set=["b/"])]
    case("宿主不支持并行却声明并行 → FAIL", "fail", par2)

    mixed = _graph()
    mixed["collaboration"] = {"mode": "isolated_parallel", "rationale": "写集互不重叠且契约清楚。",
                              "platform_supports_parallel": True}
    mixed["tasks"] = [t1, dict(t2, collaboration="serial", status="running", write_set=["b/"])]
    case("隔离并行 + 串行写任务同时运行 → FAIL", "fail", mixed)

    ro = _graph()
    ro["collaboration"] = {"mode": "read_only_parallel", "rationale": "只读调研互不写代码。",
                           "platform_supports_parallel": True}
    ro["tasks"] = [dict(ro["tasks"][0], collaboration="read_only_parallel", write_set=["a/"], status="running",
                        status_log=[{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
                                    {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "running", "reason": "开工"}])]
    case("只读并行任务声明写集 → FAIL", "fail", ro)

    bad_log = _graph()
    bad_log["tasks"][0]["status"] = "done"
    case("状态日志末态与 status 不一致 → FAIL", "fail", bad_log)

    print("task-graph selftest:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None):
    root_default = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    ap = argparse.ArgumentParser(description="多 Agent 任务图校验")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate")
    p.add_argument("--file", required=True)
    p.add_argument("--workpad", default="")
    p.add_argument("--stage", choices=("plan", "done"), default="done")
    p.add_argument("--root", default=root_default)
    p.add_argument("--repo", default="", help="任务输出相对路径的解析根；默认 = workflow root")
    p.add_argument("--json", action="store_true")
    for name in ("next", "status"):
        p = sub.add_parser(name)
        p.add_argument("--file", required=True)
        p.add_argument("--root", default=root_default)
        p.add_argument("--json", action="store_true")
    p = sub.add_parser("handoff")
    p.add_argument("--file", required=True)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("selftest")
    p.add_argument("--root", default=root_default)
    args = ap.parse_args(argv)

    if args.cmd == "selftest":
        return selftest(args.root)
    if args.cmd == "handoff":
        res = check_handoff(args.file)
        if args.json:
            print(C.dump_json({"status": res.status, "lines": res.lines}))
        else:
            res.print()
        return res.exit_code()

    graph, err = load(args.root, args.file)
    if err:
        print(f"FAIL: {err}", file=sys.stderr)
        return 2
    if args.cmd == "validate":
        res = validate_graph(args.root, graph, os.path.abspath(args.workpad) if args.workpad else "",
                             args.stage, repo_root=args.repo or None)
        if args.json:
            print(C.dump_json({"status": res.status, "lines": res.lines,
                               "overall": overall_status(graph)}))
        else:
            res.print()
            print(f"整体状态：{overall_status(graph)}")
        return res.exit_code()
    if args.cmd == "next":
        ready = ready_tasks(graph)
        payload = {"mode": (graph.get("collaboration") or {}).get("mode"),
                   "ready": [t.get("task_id") for t in ready],
                   "blocked": [t.get("task_id") for t in graph.get("tasks", [])
                               if t.get("status") == "blocked"]}
        if args.json:
            print(C.dump_json(payload))
        else:
            print(f"mode={payload['mode']} ready={payload['ready'] or '（无）'} "
                  f"blocked={payload['blocked'] or '（无）'}")
        return 0
    payload = {"overall": overall_status(graph),
               "tasks": {t.get("task_id"): t.get("status") for t in graph.get("tasks", [])}}
    if args.json:
        print(C.dump_json(payload))
    else:
        print(f"overall={payload['overall']}")
        for tid, st in payload["tasks"].items():
            print(f"  {tid}: {st}")
    return 0 if payload["overall"] in ("PASS", "IN PROGRESS") else 1


if __name__ == "__main__":
    sys.exit(main())
