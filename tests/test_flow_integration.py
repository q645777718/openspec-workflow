#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""入口集成单测：flow_gate / targetctl / new_change / /sdd 接线。"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
import verify as V  # noqa: E402
DEMO = os.path.join(ROOT, "docs", "testing", "evidence", "risk-profile-demo")
TASK_DEMO = os.path.join(ROOT, "docs", "testing", "evidence", "task-graph-demo")


def run(args, cwd=ROOT):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, "flow_gate.py")] + args,
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def run_script(script, args, cwd=ROOT):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script)] + args,
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


class FlowGateTests(unittest.TestCase):
    def test_light_demo_start_phase_and_route(self):
        tmp = tempfile.mkdtemp(prefix="flow-light-")
        try:
            change = os.path.join(tmp, "change")
            shutil.copytree(DEMO, change)
            proc = run(["start", "--change-dir", change, "--phase", "0"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            with open(os.path.join(change, ".flow", "route.json"), encoding="utf-8") as fh:
                route = json.load(fh)
            self.assertEqual(route["tier"], "light")
            self.assertIn("G0", route["required_gates"])
            self.assertEqual(route["archive_gate"], "G5")
            self.assertTrue(os.path.isfile(os.path.join(change, ".flow", "load-phase-0.json")))
            proc = run(["phase", "--change-dir", change, "--phase", "4"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("core", proc.stdout)
            self.assertIn("phase-4", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_unknown_phase_fails_closed(self):
        tmp = tempfile.mkdtemp(prefix="flow-phase-")
        try:
            change = os.path.join(tmp, "change")
            shutil.copytree(DEMO, change)
            self.assertEqual(run(["start", "--change-dir", change, "--phase", "0"]).returncode, 0)
            proc = run(["phase", "--change-dir", change, "--phase", "9"])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("未知 phase", proc.stdout + proc.stderr)
            self.assertFalse(os.path.exists(os.path.join(change, ".flow", "load-phase-9.json")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_phase_requires_start(self):
        tmp = tempfile.mkdtemp(prefix="flow-nostart-")
        try:
            change = os.path.join(tmp, "change")
            shutil.copytree(DEMO, change)
            shutil.rmtree(os.path.join(change, ".flow"), ignore_errors=True)
            proc = run(["phase", "--change-dir", change, "--phase", "1"])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("先运行 flow_gate.py start", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_dispatch_without_graph_is_not_evaluated(self):
        tmp = tempfile.mkdtemp(prefix="flow-nograph-")
        try:
            change = os.path.join(tmp, "change")
            shutil.copytree(DEMO, change)
            self.assertEqual(run(["start", "--change-dir", change, "--phase", "0"]).returncode, 0)
            proc = run(["dispatch", "--change-dir", change, "--task", "T01"])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("串行 ticket", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_dispatch_blocks_on_unfinished_dependency(self):
        tmp = tempfile.mkdtemp(prefix="flow-dispatch-")
        try:
            change = os.path.join(tmp, "change")
            os.makedirs(change)
            graph = {
                "version": 1, "change": "c", "authority": "workpad",
                "collaboration": {"mode": "serial", "rationale": "默认串行且共享文件。",
                                  "platform_supports_parallel": False},
                "tasks": [
                    {"task_id": "T01", "title": "A", "goal": "交付 A 可运行实现", "scope": "scope",
                     "inputs": [{"artifact": "contract.md", "version": "revision:abcdef123456"}],
                     "outputs": ["a.py"], "acceptance": ["A 通过"], "owner": "engineering-backend-architect",
                     "depends_on": [], "write_set": ["a/"], "test_command": "true",
                     "expected_evidence": ["evidence/T01.md"], "collaboration": "serial",
                     "status": "pending",
                     "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "创建"}]},
                    {"task_id": "T02", "title": "B", "goal": "交付 B 可运行实现", "scope": "scope",
                     "inputs": [{"artifact": "contract.md", "version": "revision:abcdef123456"}],
                     "outputs": ["b.py"], "acceptance": ["B 通过"], "owner": "engineering-backend-architect",
                     "depends_on": ["T01"], "write_set": ["b/"], "test_command": "true",
                     "expected_evidence": ["evidence/T02.md"], "collaboration": "serial",
                     "status": "ready",
                     "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "创建"},
                                    {"at": "2026-01-01T00:01:00Z", "from": "pending", "to": "ready", "reason": "排队"}]},
                ]}
            with open(os.path.join(change, "task-graph.json"), "w", encoding="utf-8") as fh:
                json.dump(graph, fh, ensure_ascii=False)
            open(os.path.join(change, "workpad.md"), "w", encoding="utf-8").write("T01 T02\n")
            proc = run(["dispatch", "--change-dir", change, "--task", "T02", "--repo", tmp])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("依赖未完成", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_task_done_rejects_missing_output(self):
        tmp = tempfile.mkdtemp(prefix="flow-taskdone-")
        try:
            change = os.path.join(tmp, "change")
            shutil.copytree(TASK_DEMO, change)
            path = os.path.join(change, "task-graph.json")
            with open(path, encoding="utf-8") as fh:
                graph = json.load(fh)
            graph["tasks"][0]["outputs"] = ["missing.py"]
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(graph, fh, ensure_ascii=False)
            proc = run(["task-done", "--change-dir", change, "--task", "T01", "--repo", tmp])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("输出不存在", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_merge_reruns_tests_and_fails_on_red(self):
        tmp = tempfile.mkdtemp(prefix="flow-merge-")
        try:
            change = os.path.join(tmp, "change")
            shutil.copytree(TASK_DEMO, change)
            os.makedirs(os.path.join(tmp, "examples", "order_export"), exist_ok=True)
            with open(os.path.join(tmp, "examples", "order_export", "order_export.py"), "w",
                      encoding="utf-8") as fh:
                fh.write("# stub\n")
            path = os.path.join(change, "task-graph.json")
            with open(path, encoding="utf-8") as fh:
                graph = json.load(fh)
            graph["tasks"][0]["test_command"] = "false"
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(graph, fh, ensure_ascii=False)
            proc = run(["merge", "--change-dir", change, "--repo", tmp])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("受影响测试失败", proc.stdout)
            self.assertTrue(os.path.isfile(os.path.join(change, ".flow", "merge-tests.log")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TargetCtlTests(unittest.TestCase):
    def test_init_check_modify_and_conflict(self):
        tmp = tempfile.mkdtemp(prefix="targetctl-")
        try:
            proc = run_script("targetctl.py", ["init", "--target", tmp])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            proc = run_script("targetctl.py", ["check", "--target", tmp, "--json"])
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["status"], "PASS")
            agents = os.path.join(tmp, ".openspec-workflow", "AGENTS.md")
            with open(agents, "a", encoding="utf-8") as fh:
                fh.write("\nlocal change\n")
            proc = run_script("targetctl.py", ["check", "--target", tmp, "--json"])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("AGENTS.md", json.loads(proc.stdout)["modified"])
            # 制造“本地+上游都改”的冲突：改清单 hash，但保留本地已改文件
            manifest = os.path.join(tmp, ".openspec-workflow", "manifest.json")
            with open(manifest, encoding="utf-8") as fh:
                data = json.load(fh)
            for entry in data["files"]:
                if entry["path"] == "AGENTS.md":
                    entry["sha256"] = "0" * 64
            with open(manifest, "w", encoding="utf-8") as fh:
                json.dump(data, fh)
            proc = run_script("targetctl.py", ["upgrade", "--target", tmp, "--on-conflict", "abort"])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("CONFLICT", proc.stderr)
            proc = run_script("targetctl.py", ["uninstall", "--target", tmp, "--confirm", "--dry-run"])
            self.assertEqual(proc.returncode, 2)  # 有本地修改被保留 ⇒ 未完全卸载
            self.assertIn("DRY-RUN remove", proc.stdout)
            proc = run_script("targetctl.py", ["uninstall", "--target", tmp, "--confirm"])
            self.assertEqual(proc.returncode, 2)  # AGENTS.md 本地修改被保留
            self.assertFalse(os.path.exists(os.path.join(tmp, ".openspec-workflow", "manifest.json")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class BaselineGateTests(unittest.TestCase):
    def _set_baselines(self, change, target):
        paths = V.load_gate_paths(ROOT)
        pad = os.path.join(change, "workpad.md")
        with open(pad, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        for i, line in enumerate(lines):
            if not line.strip().startswith("| G"):
                continue
            cells = line.split("|")
            gid = cells[1].strip()
            if gid not in ("G0", "G2", "G3"):
                continue
            rels = V.gate_files(paths, gid, "light-demo", target)
            if not rels:
                continue
            cells[3] = f" {V.aggregate(rels, target)} "
            lines[i] = "|".join(cells)
        with open(pad, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    def test_done_fails_when_baseline_is_stale(self):
        tmp = tempfile.mkdtemp(prefix="flow-baseline-")
        try:
            change = os.path.join(tmp, "openspec", "changes", "light-demo")
            shutil.copytree(DEMO, change)
            self._set_baselines(change, tmp)
            self.assertEqual(run(["start", "--change-dir", change, "--phase", "0"]).returncode, 0)
            self.assertEqual(run(["done", "--change-dir", change, "--repo", tmp]).returncode, 0)
            with open(os.path.join(change, "design.md"), "a", encoding="utf-8") as fh:
                fh.write("\n晚到的改动\n")
            proc = run(["done", "--change-dir", change, "--repo", tmp])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("baseline-hash", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class NewChangeTests(unittest.TestCase):
    def _assessed_profile(self, name, cfg):
        lines = [f"# Risk Profile: {name}", "", f"**Change**: `{name}`", "**声明档位**: `light`",
                 "**判定依据**: 纯文档/小工具改动，已确认无硬信号。", "",
                 "## 1. 变更概览", "", "| 项 | 值 |", "|---|---|",
                 "| 受影响能力数 | 1 |", "| 受影响模块数 | 1 |", "| 是否改变对外接口 | 否 |",
                 "| 是否改变数据结构 / 迁移 | 否 |", "| 是否触及权限 / 安全 | 否 |",
                 "| 是否涉及并发 / 分布式 / 顺序 | 否 |", "", "## 2. 风险信号表", "",
                 "| signal-id | 类别 | 是否命中 | 证据 | 影响 |", "|---|---|---|---|---|"]
        for sig in cfg["signals"]:
            lines.append(f"| {sig['id']} | {sig['label']} | 否 | 无相关路径/配置 | — |")
        lines += ["", "## 3. 档位判定", "", "- 计算档位: `light`", "- 声明档位: `light`",
                  "- 一致: `true`", "- 升级理由: `—`", ""]
        return "\n".join(lines)

    def test_scaffold_after_assessment_can_start(self):
        tmp = tempfile.mkdtemp(prefix="newchange-ok-")
        try:
            proc = run_script("new_change.py", ["--target", tmp, "--name", "demo",
                                                "--tier", "light", "--title", "示例"])
            self.assertEqual(proc.returncode, 0)
            change = os.path.join(tmp, "openspec", "changes", "demo")
            cfg = json.load(open(os.path.join(ROOT, "openspec", "ext", "risk-profiles.json")))
            with open(os.path.join(change, "risk-profile.md"), "w", encoding="utf-8") as fh:
                fh.write(self._assessed_profile("demo", cfg))
            proc = run(["start", "--change-dir", change, "--phase", "0"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_scaffold_defaults_to_unknown_and_start_rejects(self):
        tmp = tempfile.mkdtemp(prefix="newchange-")
        try:
            proc = run_script("new_change.py", ["--target", tmp, "--name", "demo",
                                                "--tier", "light", "--title", "示例"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            change = os.path.join(tmp, "openspec", "changes", "demo")
            proc = run(["start", "--change-dir", change, "--phase", "0"])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("低于计算档位", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class SddWiringTests(unittest.TestCase):
    def test_runtime_skills_call_flow_gate(self):
        for rel in ("runtime-skills/sdd/SKILL.md", "runtime-skills/workflow-conductor/SKILL.md"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                text = fh.read()
            self.assertIn("flow_gate.py", text)
            self.assertIn("start --change-dir", text)
            self.assertIn("phase --change-dir", text)
            self.assertIn("dispatch", text)
            self.assertIn("merge", text)
            self.assertIn("targetctl.py", text)
            self.assertIn("new_change.py", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
