#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phase 2 命令面测试：osw next / learn / run / ship 全链路（stub 验证）。

跑法::

    .venv/bin/python -m pytest -q tests/test_osw_phase2.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_learn as L  # noqa: E402
import osw_next as NX  # noqa: E402
import osw_run as RN  # noqa: E402
import osw_state as S  # noqa: E402
from gate_fixture import approve_phase  # noqa: E402


class Phase2Base(unittest.TestCase):
    """带 git 仓库 + 完整推进到 S3 的 change。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name) / "repo"
        self.repo.mkdir()
        for args in (("init",), ("config", "user.email", "t@t"), ("config", "user.name", "t")):
            subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, check=True)
        (self.repo / "scripts").mkdir()
        (self.repo / "openspec" / "changes").mkdir(parents=True)
        (self.repo / ".osw").mkdir()
        self.change = self.repo / "openspec" / "changes" / "demo"
        self.change.mkdir()
        S.init(self.change)
        for phase, name in (("S0", "issue.md"), ("S1", "plan.md"),
                            ("S2", "design.md"), ("S3", "review.md")):
            (self.change / name).write_text(f"{phase} content", encoding="utf-8")
            S.advance(self.change, phase)

    def tearDown(self):
        self._tmp.cleanup()

    def make_mutation(self):
        (self.repo / "scripts" / "impl.py").write_text("VALUE = 1\n", encoding="utf-8")


class NextTests(Phase2Base):
    def test_next_gives_only_current_phase(self):
        brief = NX.next_brief(self.change)
        self.assertEqual(brief["phase"], "S4")
        self.assertNotIn("verdict.json", brief["produce"])
        self.assertNotIn("MANIFEST", json.dumps(brief))

    def test_next_injects_memory(self):
        L.append("defect", "compileall 对空目录报错", root=self.repo)
        brief = NX.next_brief(self.change)
        self.assertTrue(any("compileall" in h for h in brief["memory_hints"]))

    def test_next_s6_is_terminal_recap(self):
        for phase, name in (("S4", "checks.json"), ("S5", "verdict.json"), ("S6", "MANIFEST.json")):
            payload = '{"verdict": "pass", "checks": []}' if name == "verdict.json" else "{}"
            (self.change / name).write_text(payload, encoding="utf-8")
            S.advance(self.change, phase)
        brief = NX.next_brief(self.change)
        self.assertEqual(brief["phase"], "S6")
        self.assertIn("终态", brief["note"])

    def test_next_md_renders(self):
        md = NX.render_md(NX.next_brief(self.change))
        self.assertIn("S4", md)
        self.assertIn("已通过阶段", md)


class LearnTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_append_and_tail(self):
        L.append("lesson", "第一条", root=self.root)
        L.append("defect", "第二条", "demo", root=self.root)
        tail = L.read_tail(2, root=self.root)
        self.assertEqual(len(tail), 2)
        self.assertIn("[defect] (demo) 第二条", tail[-1])

    def test_rejects_bad_kind(self):
        with self.assertRaises(ValueError):
            L.append("gossip", "x", root=self.root)

    def test_from_verdict_pass(self):
        change = self.root / "c"
        change.mkdir()
        (change / "verdict.json").write_text(
            json.dumps({"verdict": "pass", "change": "c", "checks": []}), encoding="utf-8"
        )
        out = L.from_verdict(change, root=self.root)
        self.assertEqual(len(out), 1)

    def test_from_verdict_fail_writes_defects(self):
        change = self.root / "c"
        change.mkdir()
        (change / "verdict.json").write_text(json.dumps({
            "verdict": "fail", "change": "c",
            "checks": [{"id": "test", "status": "fail", "rc": 1, "detail": ["1 failed"]}],
            "known_failures": [],
        }), encoding="utf-8")
        out = L.from_verdict(change, root=self.root)
        self.assertEqual(len(out), 1)
        self.assertIn("[defect]", "\n".join(L.read_tail(5, root=self.root)))


class RunTests(Phase2Base):
    def test_brief_requires_s3(self):
        rc = RN.main(["brief", "--change", str(self.change)])
        self.assertEqual(rc, 0)  # 已推进到 S3
        # 把 checks.json 补齐后强制越过到 S4 ⇒ brief 拒绝（前置只认 S3）
        (self.change / "checks.json").write_text("{}", encoding="utf-8")
        S.advance(self.change, "S4", force=True)
        # current=S4 ⇒ brief 拒绝
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "osw_run.py"),
             "brief", "--change", str(self.change)],
            capture_output=True, text=True, cwd=str(REPO_ROOT),
        )
        self.assertEqual(proc.returncode, 2)

    def test_collect_rejects_clean_tree(self):
        rc, record = RN.collect(self.change, self.repo, checks="build",
                                python=sys.executable, timeout=60)
        self.assertEqual(rc, 2)
        self.assertIsNone(record)

    def test_collect_green_advances_s4(self):
        self.make_mutation()
        (self.repo / "scripts" / "test_x.py").write_text(
            "def test_ok():\n    assert True\n", encoding="utf-8"
        )
        rc, record = RN.collect(self.change, self.repo,
                                checks="build", python=sys.executable, timeout=60)
        self.assertEqual(rc, 0, record)
        self.assertTrue((self.change / "checks.json").is_file())
        self.assertEqual(S.load(self.change)["current"], "S4")

    def test_collect_red_writes_defect_and_memory(self):
        self.make_mutation()
        (self.repo / "scripts" / "broken.py").write_text("def f(:\n", encoding="utf-8")
        rc, record = RN.collect(self.change, self.repo,
                                checks="build", python=sys.executable, timeout=60)
        self.assertEqual(rc, 1)
        self.assertTrue((self.change / "defect.md").is_file())
        self.assertTrue((S.state_dir(self.change) / "last-defect.json").is_file())
        self.assertEqual(S.load(self.change)["current"], "S3")  # 不推进
        self.assertTrue(any("[defect]" in x for x in L.read_tail(3, root=self.repo)))

    def test_auto_loop_recovers_within_attempts(self):
        self.make_mutation()
        exec_cmd = f'"{sys.executable}" "{REPO_ROOT / "scripts" / "osw_stub_executor.py"}"'
        rc = RN.main(["auto", "--change", str(self.change), "--executor-cmd", exec_cmd,
                      "--checks", "build", "--attempts", "3",
                      "--python", sys.executable, "--timeout", "60"])
        self.assertEqual(rc, 0)
        self.assertEqual(S.load(self.change)["current"], "S4")


class ShipTests(Phase2Base):
    def _reach_s5(self, verdict="pass"):
        self.make_mutation()
        (self.change / "checks.json").write_text("{}", encoding="utf-8")
        S.advance(self.change, "S4")
        (self.change / "verdict.json").write_text(
            json.dumps({"verdict": verdict, "change": "demo",
                        "checks": [{"id": "build", "status": "pass", "rc": 0, "cmd": "x",
                                    "out_sha256": "a" * 64, "duration_ms": 1, "detail": []}],
                        "known_failures": [], "repro": ["true"]}),
            encoding="utf-8",
        )
        S.advance(self.change, "S5")

    def test_ship_requires_s5_pass(self):
        import osw_ship as SP

        with self.assertRaises(S.StateError):
            SP.ship(self.change)  # 还在 S3

    def test_ship_full_flow(self):
        import osw_ship as SP

        self._reach_s5()
        approve_phase(self.change, "5")  # HITL 夹具：本用例验发布流程，不验决策
        manifest = SP.ship(self.change)
        self.assertEqual(manifest["schema"], "osw.manifest.v1")
        self.assertIn("plan.md", manifest["artifacts"])
        self.assertEqual(S.load(self.change)["current"], "S6")
        # 冻结生效：篡改可检出
        (self.change / "plan.md").write_text("tampered", encoding="utf-8")
        self.assertFalse(S.verify(self.change)["ok"])
        # 记忆沉淀
        self.assertTrue(any("发布成功" in x for x in L.read_tail(3, root=self.repo)))
        self.assertTrue((self.change / ".openspec.yaml").is_file(),
                        "ship 必须同步被跟踪声明（新 clone 据此判已发布）")
        text = (self.change / ".openspec.yaml").read_text(encoding="utf-8")
        self.assertIn("current: S6", text)
        self.assertIn("status: archived", text)

    def test_ship_marks_existing_declaration(self):
        import osw_ship as SP

        self._reach_s5()
        approve_phase(self.change, "5")
        (self.change / ".openspec.yaml").write_text(
            "name: demo\nstatus: designed\ncurrent: S2\n", encoding="utf-8")
        SP.ship(self.change)
        text = (self.change / ".openspec.yaml").read_text(encoding="utf-8")
        self.assertIn("current: S6", text)
        self.assertIn("status: archived", text)
        self.assertNotIn("current: S2", text)

    def test_fail_verdict_blocked_at_both_gates(self):
        """失败验收不能在 S5 被记成完成，也不能被 ship 放过（口径一致）。"""
        import osw_ship as SP

        self.make_mutation()
        (self.change / "checks.json").write_text("{}", encoding="utf-8")
        S.advance(self.change, "S4")

        # 门槛 1：S5 不接受 fail
        (self.change / "verdict.json").write_text(
            json.dumps({"verdict": "fail", "checks": []}), encoding="utf-8")
        with self.assertRaises(S.StateError):
            S.advance(self.change, "S5")

        # 门槛 2：合法进 S5 后把 verdict 改成 fail，ship 仍须拒绝
        (self.change / "verdict.json").write_text(
            json.dumps({"verdict": "pass", "checks": []}), encoding="utf-8")
        S.advance(self.change, "S5")
        (self.change / "verdict.json").write_text(
            json.dumps({"verdict": "fail", "checks": []}), encoding="utf-8")
        with self.assertRaises(S.StateError):
            SP.ship(self.change)


if __name__ == "__main__":
    unittest.main()
