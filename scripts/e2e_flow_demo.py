#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""真实临时项目 E2E：初始化目标仓 → 轻量变更 → 多任务隔离变更 → 汇合。

跑通的是“入口命令链”，不是模型能力评测：
- 轻量 change：flow_gate start/phase/done/archived；
- 标准 + 两任务：dispatch → 两个 worktree 实际改文件/跑测试 → task-done → merge；
- 记录命令、退出码、关键输出到 docs/testing/evidence/flow-e2e/run.log。

用法：python3 scripts/e2e_flow_demo.py [--keep]
退出码：0 全部通过；1 有失败；2 参数/环境问题。
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEMO = os.path.join(ROOT, "docs", "testing", "evidence", "risk-profile-demo")
LOG = []
FAILS = []


def log(msg=""):
    print(msg)
    LOG.append(msg)


def run(cmd, cwd, expect=0, label=""):
    proc = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    text = f"$ {' '.join(cmd) if isinstance(cmd, list) else cmd}"
    log(f"\n{text}")
    out = (proc.stdout or "") + (proc.stderr or "")
    for line in out.strip().splitlines()[-8:]:
        log("  " + line)
    log(f"  exit={proc.returncode}")
    if expect is not None and proc.returncode != expect:
        FAILS.append(f"{label or text}: exit={proc.returncode}, expected {expect}")
    return proc


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def sha256(text):
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def git(target, *args, expect=0, label=""):
    return run(["git", "-C", target] + list(args), ROOT, expect=expect, label=label)


def setup_target(base):
    target = os.path.join(base, "target")
    os.makedirs(os.path.join(target, "pkg", "a"))
    os.makedirs(os.path.join(target, "pkg", "b"))
    os.makedirs(os.path.join(target, "tests"))
    for p in ("pkg/__init__.py", "pkg/a/__init__.py", "pkg/b/__init__.py", "tests/__init__.py"):
        write(os.path.join(target, p), "")
    write(os.path.join(target, ".gitignore"), "__pycache__/\n*.pyc\n")
    write(os.path.join(target, "pkg/a/value.py"), "VALUE = 1\n")
    write(os.path.join(target, "pkg/b/value.py"), "VALUE = 2\n")
    write(os.path.join(target, "tests/test_a.py"),
          "import unittest\nfrom pkg.a.value import VALUE\n\n"
          "class ATest(unittest.TestCase):\n    def test_value(self):\n        self.assertEqual(VALUE, 3)\n")
    write(os.path.join(target, "tests/test_b.py"),
          "import unittest\nfrom pkg.b.value import VALUE\n\n"
          "class BTest(unittest.TestCase):\n    def test_value(self):\n        self.assertEqual(VALUE, 4)\n")
    git(target, "init", expect=0)
    git(target, "config", "user.name", "e2e")
    git(target, "config", "user.email", "e2e@example.invalid")
    git(target, "add", "-A")
    git(target, "commit", "-m", "init", expect=0)
    return target


def recompute_baselines(change_dir, target):
    """用安装后的 verify.py 复算 G0/G2/G3/G4/G5 的 baseline-hash（能复算才写）。"""
    scripts = os.path.join(target, ".openspec-workflow", "scripts")
    sys.path.insert(0, scripts)
    import verify as V  # noqa: E402
    name = os.path.basename(os.path.normpath(change_dir))
    paths = V.load_gate_paths(os.path.join(target, ".openspec-workflow"))
    pad_path = os.path.join(change_dir, "workpad.md")
    lines = open(pad_path, encoding="utf-8").read().splitlines()
    changed = []
    for i, line in enumerate(lines):
        if not line.strip().startswith("| G"):
            continue
        cells = line.split("|")
        gid = cells[1].strip()
        if gid not in ("G0", "G2", "G3", "G4", "G5"):
            continue
        rels = V.gate_files(paths, gid, name, target)
        if not rels:
            continue
        h = V.aggregate(rels, target)
        cells[3] = f" {h} "
        lines[i] = "|".join(cells)
        changed.append(f"{gid}={h}")
    write(pad_path, "\n".join(lines) + "\n")
    return changed


def light_demo(target):
    change = os.path.join(target, "openspec", "changes", "light-demo")
    shutil.copytree(DEMO, change)
    wf = os.path.join(target, ".openspec-workflow", "scripts", "flow_gate.py")
    cmd = [sys.executable, wf]
    log("\n=== LIGHT CHANGE ===")
    run(cmd + ["start", "--change-dir", change, "--phase", "0"], target, label="light start")
    for phase in ("1", "2", "3", "4"):
        run(cmd + ["phase", "--change-dir", change, "--phase", phase], target,
            label=f"light phase {phase}")
    hashes = recompute_baselines(change, target)
    log("  baselines: " + ", ".join(hashes))
    log("  EXPECTED: light 演示没有契约落地文件集（G4）与归档目录（G5）⇒ done/archived 必须 NOT EVALUATED")
    run(cmd + ["done", "--change-dir", change, "--repo", target], target, expect=2,
        label="light done expected NOT EVALUATED")
    run(cmd + ["archived", "--change-dir", change], target, expect=2,
        label="light archived expected NOT EVALUATED")
    return change


def standard_profile(name):
    cfg = json.load(open(os.path.join(ROOT, "openspec", "ext", "risk-profiles.json")))
    lines = [f"# Risk Profile: {name}", "", f"**Change**: `{name}`", "**声明档位**: `standard`",
             "**判定依据**: 跨 pkg/a 与 pkg/b 两个模块，且测试可见行为变化。", "",
             "## 1. 变更概览", "", "| 项 | 值 |", "|---|---|",
             "| 受影响能力数 | 1 |", "| 受影响模块数 | 2 |", "| 是否改变对外接口 | 否 |",
             "| 是否改变数据结构 / 迁移 | 否 |", "| 是否触及权限 / 安全 | 否 |",
             "| 是否涉及并发 / 分布式 / 顺序 | 否 |", "", "## 2. 风险信号表", "",
             "| signal-id | 类别 | 是否命中 | 证据 | 影响 |", "|---|---|---|---|---|"]
    for sig in cfg["signals"]:
        if sig["id"] == "cross-module":
            hit, ev = "是", "pkg/a 与 pkg/b 两个模块"
        elif sig["id"] == "user-facing":
            hit, ev = "是", "测试可见行为变化"
        else:
            hit, ev = "否", "无相关路径/配置"
        lines.append(f"| {sig['id']} | {sig['label']} | {hit} | {ev} | — |")
    lines += ["", "## 3. 档位判定", "", "- 计算档位: `standard`", "- 声明档位: `standard`",
              "- 一致: `true`", "- 升级理由: `—`", ""]
    return "\n".join(lines)


def make_standard(target):
    change = os.path.join(target, "openspec", "changes", "multi-demo")
    shutil.copytree(DEMO, change)
    write(os.path.join(change, "risk-profile.md"), standard_profile("multi-demo"))
    write(os.path.join(change, "architecture.md"), "# Architecture\n\n两个独立模块，无共享状态。\n")
    write(os.path.join(change, "selection-matrix.md"), "# Selection\n\n| 方案 | 结论 |\n|---|---|\n| 直接改两模块 | 采用 |\n")
    write(os.path.join(change, "architecture-fitness.md"), "# Fitness\n\n| QAS | 检查 | 结果 |\n|---|---|---|\n| 可验证 | 分模块测试 | pass |\n")
    with open(os.path.join(change, "execution-contract.md"), "a", encoding="utf-8") as fh:
        fh.write("\n**落地文件集**:\n  - `pkg/a/value.py`\n  - `pkg/b/value.py`\n")
    log_path = os.path.join(change, "evidence")
    os.makedirs(log_path, exist_ok=True)
    return change


def task(task_id, write_dir, test):
    return {
        "task_id": task_id, "title": f"实现 {task_id}", "goal": f"交付 {task_id} 的可运行改动",
        "scope": f"只改 {write_dir}", "inputs": [{"artifact": "execution-contract.md",
                                               "version": "revision:abcdef123456"}],
        "outputs": [f"{write_dir}/value.py"], "acceptance": [f"{test} 通过"],
        "owner": "engineering-backend-architect", "depends_on": [],
        "write_set": [f"{write_dir}/"], "test_command": test,
        "expected_evidence": [f"evidence/{task_id}-test-results.md"],
        "collaboration": "isolated_parallel", "worktree": f"../wt-{task_id}",
        "status": "pending",
        "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "创建"}],
    }


def write_graph(change, tasks, integration=False):
    graph = {
        "version": 1, "change": "multi-demo", "authority": "workpad",
        "collaboration": {"mode": "isolated_parallel",
                          "rationale": "两模块写集不重叠、契约清楚、宿主支持 worktree。",
                          "platform_supports_parallel": True},
        "integration_review": {
            "reviewer": "engineering-code-reviewer",
            "verdict": "pass" if integration else "not_evaluated",
            "scope": ["T01", "T02"],
            "cross_task_checks": ["接口一致", "共享状态", "重复实现", "契约兼容", "完整测试结果"],
            "findings": [], "basis": "已复核两模块互不依赖并重跑测试。" if integration
            else "等待任务完成",
        },
        "tasks": tasks,
    }
    write(os.path.join(change, "task-graph.json"), json.dumps(graph, ensure_ascii=False, indent=2) + "\n")


def mark_done(t, diff_sha):
    t["status"] = "done"
    t["status_log"] = [
        {"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "创建"},
        {"at": "2026-01-01T00:01:00Z", "from": "pending", "to": "ready", "reason": "依赖已清"},
        {"at": "2026-01-01T00:02:00Z", "from": "ready", "to": "running", "reason": "开工"},
        {"at": "2026-01-01T00:03:00Z", "from": "running", "to": "review", "reason": "提审"},
        {"at": "2026-01-01T00:04:00Z", "from": "review", "to": "done", "reason": "双轴评审通过"},
    ]
    t["handoff"] = {"artifact": f"handoff-{t['task_id']}.md", "open_items": [], "blockers": []}
    t["review"] = {
        "spec": {"reviewer": "engineering-code-reviewer", "verdict": "pass", "diff_sha": diff_sha,
                 "findings": [], "basis": "diff 与契约/验收一致。"},
        "quality": {"reviewer": "engineering-code-reviewer", "verdict": "pass", "diff_sha": diff_sha,
                    "findings": [], "basis": "可读性与边界通过；测试非占位。"},
    }


def handoff_text(tid, test, diff_sha):
    return f"""# Handoff: {tid}

**Task**: `{tid}`
**From**: `engineering-backend-architect`
**To**: `engineering-code-reviewer`
**协作模式**: `isolated_parallel`
**输入版本**: `execution-contract.md@revision:abcdef123456`

## 1. 已完成

- 在独立 worktree 完成改动；diff sha256={diff_sha}。

## 2. 修改文件

- `{tid}` 对应 value.py。

## 3. 测试命令与结果

```text
$ {test}
OK
exit=0
```

## 4. 未决项

- 无

## 5. 阻塞项

- 无

## 6. 下一步

- 汇合与整体评审。

## 7. 产物位置

- 证据：`evidence/{tid}-test-results.md`
- 评审：`task-graph.json`
"""


def run_task_worktree(target, change, t, new_value):
    tid = t["task_id"]
    wf = os.path.join(target, ".openspec-workflow", "scripts", "worktree_iso.sh")
    wt = os.path.join(os.path.dirname(target), f"wt-{tid}")
    rel_pkg = "pkg/a" if tid == "T01" else "pkg/b"
    test = t["test_command"]
    run(["bash", wf, "create", "--repo", target, "--task", tid, "--path", wt, "--base", "HEAD"],
        target, label=f"{tid} worktree create")
    write(os.path.join(wt, rel_pkg, "value.py"), f"VALUE = {new_value}\n")
    run(["bash", wf, "check", "--repo", target, "--path", wt,
         "--allow", f"{rel_pkg}/,tests/test_{tid[-1].lower()}.py"], target,
        label=f"{tid} write-set check")
    run(test, wt, label=f"{tid} test in worktree")
    diff = subprocess.run(["git", "-C", wt, "diff", "--", rel_pkg, "tests"], capture_output=True,
                          text=True).stdout
    diff_sha = sha256(diff)
    git(wt, "add", "-A", label=f"{tid} add")
    git(wt, "commit", "-m", f"{tid} impl", label=f"{tid} commit")
    shutil.copy2(os.path.join(wt, rel_pkg, "value.py"), os.path.join(target, rel_pkg, "value.py"))
    run(["bash", wf, "clean", "--repo", target, "--path", wt, "--confirm"], target,
        label=f"{tid} worktree clean")
    branch = subprocess.run(["git", "-C", target, "branch", "--list", f"iso/{tid}-*", "--format=%(refname:short)"],
                            capture_output=True, text=True).stdout.strip().splitlines()
    for b in branch:
        git(target, "branch", "-D", b, expect=None, label=f"{tid} delete branch")
    write(os.path.join(change, "evidence", f"{tid}-test-results.md"),
          f"# {tid} tests\n\n```text\n$ {test}\nOK\nexit=0\n```\n")
    write(os.path.join(change, f"handoff-{tid}.md"), handoff_text(tid, test, diff_sha))
    return diff_sha


def multi_demo(target):
    change = make_standard(target)
    wf = os.path.join(target, ".openspec-workflow", "scripts", "flow_gate.py")
    cmd = [sys.executable, wf]
    log("\n=== STANDARD MULTI-TASK CHANGE ===")
    t1 = task("T01", "pkg/a", "python3 -m unittest tests.test_a")
    t2 = task("T02", "pkg/b", "python3 -m unittest tests.test_b")
    t2["depends_on"] = ["T01"]
    t1["status"] = "ready"
    t1["status_log"].append({"at": "2026-01-01T00:01:00Z", "from": "pending", "to": "ready",
                             "reason": "依赖已清"})
    write_graph(change, [t1, t2])
    run(cmd + ["start", "--change-dir", change, "--phase", "0"], target, label="multi start")
    run(cmd + ["phase", "--change-dir", change, "--phase", "3", "--repo", target], target,
        label="multi phase 3")
    run(cmd + ["dispatch", "--change-dir", change, "--task", "T01", "--repo", target], target,
        label="multi dispatch T01")
    run(cmd + ["dispatch", "--change-dir", change, "--task", "T02", "--repo", target],
        target, expect=1, label="multi dispatch T02 must fail before T01 done")
    d1 = run_task_worktree(target, change, t1, 3)
    t1_done = task("T01", "pkg/a", "python3 -m unittest tests.test_a")
    t1_done["depends_on"] = []
    mark_done(t1_done, d1)
    t2_ready = task("T02", "pkg/b", "python3 -m unittest tests.test_b")
    t2_ready["depends_on"] = ["T01"]
    t2_ready["status"] = "ready"
    t2_ready["status_log"].append({"at": "2026-01-01T00:01:00Z", "from": "pending", "to": "ready",
                                   "reason": "T01 已完成"})
    write_graph(change, [t1_done, t2_ready])
    run(cmd + ["dispatch", "--change-dir", change, "--task", "T02", "--repo", target], target,
        label="multi dispatch T02")
    d2 = run_task_worktree(target, change, t2, 4)
    t2_done = task("T02", "pkg/b", "python3 -m unittest tests.test_b")
    t2_done["depends_on"] = ["T01"]
    mark_done(t2_done, d2)
    write_graph(change, [t1_done, t2_done], integration=True)
    write(os.path.join(change, "workpad.md"),
          open(os.path.join(change, "workpad.md"), encoding="utf-8").read()
          + "\n| multi-demo | 3 | engineering-backend-architect | T01 | 1 |\n"
            "| multi-demo | 3 | engineering-backend-architect | T02 | 1 |\n")
    hashes = recompute_baselines(change, target)
    log("  baselines: " + ", ".join(hashes))
    run(cmd + ["task-done", "--change-dir", change, "--task", "T01", "--repo", target], target,
        label="multi task-done T01")
    run(cmd + ["task-done", "--change-dir", change, "--task", "T02", "--repo", target], target,
        label="multi task-done T02")
    run(cmd + ["merge", "--change-dir", change, "--repo", target], target, label="multi merge")
    run(cmd + ["done", "--change-dir", change, "--repo", target], target, label="multi done")
    archive = os.path.join(target, "openspec", "changes", "archive", "multi-demo")
    write(os.path.join(archive, "archive-report.md"), "# Archive report: multi-demo\n\n同步完成。\n")
    hashes = recompute_baselines(change, target)
    log("  archive baselines: " + ", ".join(hashes))
    run(cmd + ["archived", "--change-dir", change], target, label="multi archived")
    return change


def main(argv=None):
    ap = argparse.ArgumentParser(description="临时项目 E2E")
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args(argv)
    base = tempfile.mkdtemp(prefix="openspec-e2e-")
    log(f"E2E base = {base}")
    target = setup_target(base)
    log("\n=== TARGET INIT ===")
    run([sys.executable, os.path.join(ROOT, "scripts", "targetctl.py"), "init", "--target", target],
        target, label="target init")
    run([sys.executable, os.path.join(ROOT, "scripts", "targetctl.py"), "check", "--target", target,
         "--json"], target, label="target check")
    light_demo(target)
    multi_demo(target)
    run([sys.executable, os.path.join(ROOT, "scripts", "targetctl.py"), "check", "--target", target,
         "--json"], target, label="target check after")
    status = "PASS" if not FAILS else "FAIL"
    log(f"\nRESULT={status}（light done/archived 预期 NOT EVALUATED；standard G4/G5 正例 PASS）")
    if FAILS:
        for f in FAILS:
            log(f"  - {f}")
    out_dir = os.path.join(ROOT, "docs", "testing", "evidence", "flow-e2e")
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    log_path = os.path.join(out_dir, f"run-{stamp}.log")
    write(log_path, "\n".join(LOG) + "\n")
    log(f"log: {log_path}")
    if not args.keep:
        shutil.rmtree(base, ignore_errors=True)
    else:
        log(f"kept: {base}")
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
