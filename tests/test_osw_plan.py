#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw plan 回归 —— 目标驱动规划器（A* + 每步重规划）。

对应 change ``planner-astar-replan`` 的 DoD：

- D1 新 change 从 S0 起步能算出完整路径
- D2 执行一步后重规划：路径变短、不含已完成动作；红回流时重跑检查留在路径上
- D3 形状选型：Maven / Node / Python 仓得到不同构建动作
- D4 自定义动作：``.osw/actions.json`` 合并进规划空间；违规条目拒绝并指明字段
- D5 只读 + 确定性：连跑两次输出一致，state.json 哈希不变，不落任何文件
- D6 干净失败：未初始化 / 不可达目标 → 单行错误 + 退出码，无 traceback
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import osw_plan as P  # noqa: E402
import osw_state as S  # noqa: E402

PLAN = SCRIPTS / "osw_plan.py"

DOD_PLAN = """# Plan: demo

## Definition of Done（每条必须可判定）

| id | Given | When | Then | 验证命令 |
|----|-------|------|------|----------|
| D1 | 有输入 | 跑命令 | 有输出 | `pytest -q` |
| D2 | 有状态 | 再跑 | 变了 | `pytest -q` |
"""


def run_plan(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(PLAN), *args],
        cwd=str(cwd or ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class PlanTestCase(unittest.TestCase):
    """每个用例一个独立临时仓（含 openspec/changes/<name> 骨架）。"""

    name = "demo"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name) / "repo"
        self.change = self.repo / "openspec" / "changes" / self.name
        self.change.mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # -- helpers
    def scaffold(self) -> None:
        S.init(self.change)
        (self.change / "issue.md").write_text("# Issue\n", encoding="utf-8")
        (self.change / "plan.md").write_text(DOD_PLAN, encoding="utf-8")
        (self.change / "design.md").write_text("# Design\n", encoding="utf-8")

    def goto(self, phase: str) -> None:
        """从**当前**阶段逐步推进到 phase（状态机不允许跳步，测试也不该绕过门禁）。"""
        current = S.load(self.change).get("current")
        start = 0 if current is None else S.PHASES.index(current) + 1
        for step in S.PHASES[start: S.PHASES.index(phase) + 1]:
            S.advance(self.change, step, by="test")

    def write_artifacts(self) -> None:
        (self.change / "review.md").write_text("**结论**：`pass`\n", encoding="utf-8")
        (self.change / "checks.json").write_text(
            json.dumps({"checks": [{"id": "test", "status": "pass"}]}), encoding="utf-8")
        (self.change / "verdict.json").write_text('{"verdict": "pass"}', encoding="utf-8")
        (self.change / "MANIFEST.json").write_text("{}", encoding="utf-8")

    def ids(self, result: dict) -> list[str]:
        return [step["id"] for step in (result["path"] or [])]

    def state_digest(self) -> str:
        return hashlib.sha256(S.state_path(self.change).read_bytes()).hexdigest()


class FreshScaffoldTests(PlanTestCase):
    """D1：S0 起步能算出完整路径。"""

    def test_fresh_scaffold_has_path(self) -> None:
        self.scaffold()
        result = P.plan(self.change, self.repo, [])
        self.assertTrue(result["reached"])
        steps = self.ids(result)
        self.assertEqual(steps[0], "advance:S0", "S0 前必须先推进状态")
        self.assertEqual(steps[-1], "ship")
        self.assertIn("cold-review", steps)

    def test_missing_artifacts_are_human_steps(self) -> None:
        """连 issue.md 都没有时，路径从「写 issue.md」开始——不是假不可达。"""
        S.init(self.change)
        result = P.plan(self.change, self.repo, [])
        self.assertTrue(result["reached"])
        self.assertEqual(self.ids(result)[0], "write:issue.md")
        self.assertEqual(result["path"][0]["kind"], "human")

    def test_missing_state_json_is_clean_error(self) -> None:
        """D6：未初始化 → 单行 ❌，exit 1，无 traceback。"""
        proc = run_plan("--change", str(self.change), "--repo", str(self.repo))
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertIn("❌", proc.stderr)
        self.assertIn("未初始化", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)


class ReplanTests(PlanTestCase):
    """D2：每执行一步就重规划。"""

    def test_replans_after_step(self) -> None:
        self.scaffold()
        self.goto("S2")
        first = P.plan(self.change, self.repo, [])
        self.assertEqual(self.ids(first)[0], "cold-review")

        # 执行第一步：冷评审产出 review.md，再推进到 S3
        (self.change / "review.md").write_text("**结论**：`pass`\n", encoding="utf-8")
        self.goto("S3")

        second = P.plan(self.change, self.repo, [])
        self.assertTrue(second["reached"])
        self.assertNotIn("cold-review", self.ids(second))
        self.assertNotIn("advance:S3", self.ids(second))
        self.assertLess(len(second["path"]), len(first["path"]), "重规划后剩余路径应变短")

    def test_red_check_replans_to_rerun(self) -> None:
        """红回流：checks 未绿时，重跑检查仍在路径上（事实驱动，不是固定重试）。"""
        self.scaffold()
        self.goto("S2")
        (self.change / "review.md").write_text("**结论**：`pass`\n", encoding="utf-8")
        self.goto("S3")
        (self.change / "checks.json").write_text(
            json.dumps({"checks": [{"id": "test", "status": "fail"}]}), encoding="utf-8")
        (self.repo / "requirements-dev.txt").write_text("pytest\n", encoding="utf-8")
        result = P.plan(self.change, self.repo, [])
        self.assertNotIn("checks:green", result["facts"])
        self.assertIn("python-verify", self.ids(result))


class ShapeTests(PlanTestCase):
    """D3：计划随架构选型而变。"""

    def _action(self, aid: str) -> dict:
        return [a for a in P.build_actions(self.change, self.repo, P.load_facts(self.change))
                if a["id"] == aid][0]

    def test_python_repo_uses_osw_check(self) -> None:
        self.scaffold()
        (self.repo / "tests").mkdir()
        (self.repo / "tests" / "test_x.py").write_text("", encoding="utf-8")
        self.assertEqual(P.detect_shape(self.repo)[0], "python")
        self.assertIn("osw check", self._action("python-verify")["cmd"])

    def test_maven_repo_gets_maven_action(self) -> None:
        self.scaffold()
        (self.repo / "pom.xml").write_text("<project/>", encoding="utf-8")
        self.assertEqual(P.detect_shape(self.repo)[0], "maven")
        action = self._action("maven-verify")
        self.assertEqual(action["cmd"], "mvn -q test")
        self.assertIn("note", action, "多模块仓必须提示 -pl 限定")
        self.assertNotIn("python-verify",
                         [a["id"] for a in P.build_actions(
                             self.change, self.repo, P.load_facts(self.change))])

    def test_node_repo_requires_test_script(self) -> None:
        """只有 package.json 不算 Node 仓——本仓就是这样（无 test 脚本）。"""
        self.scaffold()
        (self.repo / "package.json").write_text(
            json.dumps({"scripts": {"verify": "python3 x.py"}}), encoding="utf-8")
        self.assertNotIn("node", P.detect_shape(self.repo))
        (self.repo / "package.json").write_text(
            json.dumps({"scripts": {"test": "jest"}}), encoding="utf-8")
        self.assertIn("node", P.detect_shape(self.repo))

    def test_shape_changes_command(self) -> None:
        self.scaffold()
        self.goto("S2")
        (self.repo / "pom.xml").write_text("<project/>", encoding="utf-8")
        result = P.plan(self.change, self.repo, [])
        step = [s for s in result["path"] if s["id"] == "maven-verify"][0]
        self.assertEqual(step["cmd"], "mvn -q test")


class CustomActionTests(PlanTestCase):
    """D4：业务接入即加注册表条目；违规条目拒绝并指明字段。"""

    def _write_registry(self, payload: dict) -> None:
        (self.repo / ".osw").mkdir(exist_ok=True)
        (self.repo / ".osw" / "actions.json").write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    def test_custom_action_enters_plan(self) -> None:
        self.scaffold()
        self.goto("S2")
        (self.repo / "requirements-dev.txt").write_text("pytest\n", encoding="utf-8")
        self._write_registry({"actions": [{
            "id": "kafka-integration", "kind": "tool",
            "pre": ["checks:green"], "post": ["evidence:kafka"],
            "cmd": "bash scripts/kafka-local.sh --verify"}]})
        result = P.plan(self.change, self.repo, ["evidence:kafka"])
        self.assertTrue(result["reached"], result["unreachable"])
        steps = self.ids(result)
        self.assertIn("custom:kafka-integration", steps)
        self.assertGreater(steps.index("custom:kafka-integration"), steps.index("python-verify"),
                           "自定义动作的前置事实 checks:green 必须先被满足")

    def test_missing_fields_are_named(self) -> None:
        self.scaffold()
        self._write_registry({"actions": [{"id": "x", "pre": [], "post": []}]})
        with self.assertRaises(P.PlanError) as ctx:
            P.plan(self.change, self.repo, [])
        self.assertIn("cmd", str(ctx.exception), "必须指明缺的字段名")

    def test_empty_pre_is_legal(self) -> None:
        """pre: [] 是合法前置（无前置），不能被当成缺字段。"""
        self.scaffold()
        self._write_registry({"actions": [{
            "id": "noop", "pre": [], "post": ["evidence:noop"], "cmd": "true"}]})
        actions = P.build_actions(self.change, self.repo, P.load_facts(self.change))
        self.assertIn("custom:noop", [a["id"] for a in actions])

    def test_duplicate_and_bad_kind_rejected(self) -> None:
        self.scaffold()
        for payload, needle in (
            ({"actions": [{"id": "a", "pre": [], "post": [], "cmd": "x"},
                          {"id": "a", "pre": [], "post": [], "cmd": "y"}]}, "id 重复"),
            ({"actions": [{"id": "a", "pre": [], "post": [], "cmd": "x", "kind": "magic"}]},
             "kind 非法"),
            ({"actions": [{"id": "a", "pre": "x", "post": [], "cmd": "x"}]}, "字符串数组"),
        ):
            self._write_registry(payload)
            with self.assertRaises(P.PlanError) as ctx:
                P.plan(self.change, self.repo, [])
            self.assertIn(needle, str(ctx.exception), payload)

    def test_unreachable_goal_reports_missing_fact(self) -> None:
        """N2：任何动作都产生不了的事实 → reached=False 且列出该事实，exit 2。"""
        self.scaffold()
        result = P.plan(self.change, self.repo, ["evidence:never"])
        self.assertFalse(result["reached"])
        self.assertIn("evidence:never", result["unreachable"])
        proc = run_plan("--change", str(self.change), "--repo", str(self.repo),
                        "--goal", "evidence:never")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("evidence:never", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)


class ReadOnlyAndDeterministicTests(PlanTestCase):
    """D5 / N3：规划器只读，且确定性。"""

    def test_readonly_and_deterministic(self) -> None:
        self.scaffold()
        self.goto("S2")
        before = self.state_digest()
        first = run_plan("--change", str(self.change), "--repo", str(self.repo))
        second = run_plan("--change", str(self.change), "--repo", str(self.repo))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout, "同一状态两次规划必须逐字一致")
        self.assertEqual(before, self.state_digest(), "规划器不得改写 state.json")

    def test_no_files_created(self) -> None:
        self.scaffold()
        self.goto("S2")
        before = sorted(p.name for p in self.change.rglob("*"))
        P.plan(self.change, self.repo, [])
        self.assertEqual(before, sorted(p.name for p in self.change.rglob("*")))

    def test_json_output_has_next(self) -> None:
        self.scaffold()
        self.goto("S2")
        proc = run_plan("--change", str(self.change), "--repo", str(self.repo), "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["next"]["id"], "cold-review")
        self.assertEqual(data["steps"], len(data["path"]))
        self.assertIsInstance(data["path"][0]["post"], list)


class GoalSatisfiedTests(PlanTestCase):
    """已完成目标：空路径 + exit 0（不是「不可达」）。"""

    def test_goal_already_satisfied(self) -> None:
        self.scaffold()
        self.write_artifacts()
        self.goto("S6")
        result = P.plan(self.change, self.repo, [])
        self.assertTrue(result["reached"])
        self.assertEqual(result["path"], [])
        proc = run_plan("--change", str(self.change), "--repo", str(self.repo))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("目标已达", proc.stdout)


class AstarUnitTests(unittest.TestCase):
    """A* 本体：最优性 / 不可达 / 空目标 / 预算。"""

    def _a(self, aid: str, pre: set[str], post: set[str]) -> dict:
        return {"id": aid, "kind": "tool", "pre": frozenset(pre),
                "post": frozenset(post), "cmd": aid}

    def test_prefers_short_path(self) -> None:
        acts = [self._a("long1", set(), {"a"}),
                self._a("long2", {"a"}, {"b"}),
                self._a("direct", set(), {"b"})]
        path = P.astar({"s"}, {"b"}, acts)
        self.assertEqual([s["id"] for s in path], ["direct"])

    def test_unreachable_is_none(self) -> None:
        self.assertIsNone(P.astar({"s"}, {"nope"}, [self._a("a", set(), {"a"})]))

    def test_goal_already_met_is_empty_path(self) -> None:
        self.assertEqual(P.astar({"s"}, {"s"}, []), [])

    def test_requires_preconditions(self) -> None:
        self.assertIsNone(P.astar({"s"}, {"b"}, [self._a("a", {"need"}, {"b"})]))

    def test_budget_exceeded_is_explicit(self) -> None:
        """预算耗尽必须显式报错，不能冒充「不可达」。"""
        acts = [self._a(f"a{i}", set(), {f"f{i}"}) for i in range(30)]
        old = P.MAX_EXPANSIONS
        P.MAX_EXPANSIONS = 3
        try:
            with self.assertRaises(P.PlanError):
                P.astar({"s"}, {"unreachable-x"}, acts)
        finally:
            P.MAX_EXPANSIONS = old


if __name__ == "__main__":
    unittest.main()
