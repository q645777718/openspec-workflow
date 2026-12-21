#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HITL 硬门禁回归 —— 决策缺失即阻断推进与发布。

对应 change ``hitl-hard-gate`` 的 DoD（D1–D10）。

**本文件刻意不使用** ``gate_fixture.approve_phase`` 的「一键全批」语义来掩盖失败：
每个用例只批准它需要的那一类决策，从而证明「缺哪类就卡哪类」。
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_state as S  # noqa: E402
import verify as V  # noqa: E402
from gate_fixture import approve_phase  # noqa: E402


def run_osw(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "osw.py"), *args],
        cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )


class GateCase(unittest.TestCase):
    """每个用例一个独立仓 + change（S0 产物齐备）。"""

    name = "demo"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name) / "repo"
        self.change = self.repo / "openspec" / "changes" / self.name
        self.change.mkdir(parents=True)
        S.init(self.change)
        (self.change / "issue.md").write_text("# Issue\n", encoding="utf-8")
        (self.change / "plan.md").write_text("# Plan\n", encoding="utf-8")
        (self.change / "design.md").write_text("# Design\n", encoding="utf-8")
        (self.change / "review.md").write_text("**结论**：`pass`\n", encoding="utf-8")
        (self.change / "checks.json").write_text(
            json.dumps({"checks": [{"id": "test", "status": "pass"}]}), encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()


class UnconfiguredTests(GateCase):
    """D1 / D2：未初始化 = 拒绝推进。"""

    def test_unconfigured_blocks(self) -> None:
        with self.assertRaises(S.StateError) as ctx:
            S.require_decisions_ok(self.change, "0")
        msg = str(ctx.exception)
        self.assertIn("unconfigured", msg)
        self.assertIn("requirement_scope", msg, "必须点名缺哪类决策")
        self.assertIn("decision_ctl.py init", msg, "必须给可复制的补救命令")

    def test_cli_advance_blocks_unconfigured(self) -> None:
        proc = run_osw("state", "advance", "--change", str(self.change),
                        "--phase", "S0", cwd=self.repo)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("决策门禁", proc.stderr + proc.stdout)

    def test_force_does_not_bypass_decisions(self) -> None:
        """--force 只跳阶段序，不跳决策门禁。"""
        proc = run_osw("state", "advance", "--change", str(self.change),
                        "--phase", "S0", "--force", cwd=self.repo)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(S.load(self.change)["current"], None, "不得写入推进状态")


class MissingDecisionTests(GateCase):
    """D3：已配置但缺某类 → 阻断并点名。"""

    def test_advance_blocks_missing(self) -> None:
        approve_phase(self.change, "0")  # 批准 Phase 0 的全部类型
        S.require_decisions_ok(self.change, "0")  # 不抛
        with self.assertRaises(S.StateError) as ctx:
            S.require_decisions_ok(self.change, "3")
        self.assertIn("privilege_escalation", str(ctx.exception))

    def test_phase_without_requirements_is_not_blocked(self) -> None:
        """S4 的 phase_requirements 为空 ⇒ 不得误伤。"""
        S.require_decisions_ok(self.change, "4")  # 不抛即通过


class ApprovedTests(GateCase):
    """D4：全部获批 → 放行。"""

    def test_advance_passes_when_approved(self) -> None:
        approved = approve_phase(self.change, "0")
        self.assertEqual(
            sorted(approved),
            ["acceptance_criteria_change", "requirement_scope", "risk_acceptance"],
        )
        S.require_decisions_ok(self.change, "0")
        proc = run_osw("state", "advance", "--change", str(self.change),
                        "--phase", "S0", cwd=self.repo)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(S.load(self.change)["current"], "S0")


class ShipTests(GateCase):
    """D5 / D6：发布前 L3 决策必须获批。"""

    def _verdict(self) -> None:
        (self.change / "verdict.json").write_text(
            json.dumps({"verdict": "pass", "checks": [], "known_failures": []}),
            encoding="utf-8")

    def _goto_s5(self) -> None:
        """用库层原语推进到 S5（不经过门禁）；门禁由随后的 CLI 验证。"""
        for phase in ("S0", "S1", "S2", "S3", "S4", "S5"):
            S.advance(self.change, phase, by="test")

    def test_ship_blocks_missing(self) -> None:
        self._verdict()
        self._goto_s5()
        proc = run_osw("ship", "--change", str(self.change), cwd=self.repo)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("决策门禁", proc.stderr + proc.stdout)
        self.assertFalse((self.change / "MANIFEST.json").exists(), "不得留下发布产物")

    def test_ship_passes_when_approved(self) -> None:
        self._verdict()
        approve_phase(self.change, "5")
        S.require_decisions_ok(self.change, "5")  # 不抛


class VerifyDecisionTests(GateCase):
    """D7 / D8：verify.py decision 升 FAIL，归档豁免。"""

    def setUp(self) -> None:
        super().setUp()
        # check_decisions 依赖仓库配置（load_cfg 读 scripts/invariants.json）。
        (self.repo / "scripts").mkdir(exist_ok=True)
        (self.repo / "scripts" / "invariants.json").write_text(
            (REPO_ROOT / "scripts" / "invariants.json").read_text(encoding="utf-8"),
            encoding="utf-8")

    def _report(self) -> V.Report:
        report = V.Report()
        V.check_decisions(str(self.repo), V.load_cfg(str(self.repo)), report)
        return report

    def test_verify_decision_fatal(self) -> None:
        report = self._report()
        rows = {row[0]: row for row in report.rows}
        self.assertIn("decision", rows)
        self.assertEqual(rows["decision"][1], V.FAIL,
                         "未配置决策门禁的活动 change 必须判 FAIL（不再 advisory）")
        detail = " ".join(rows["decision"][2])
        self.assertIn("未初始化", detail)

    def test_archived_exempt(self) -> None:
        (self.change / ".openspec.yaml").write_text(
            "name: demo\nstatus: archived\n", encoding="utf-8")
        report = self._report()
        rows = {row[0]: row for row in report.rows}
        self.assertEqual(rows["decision"][1], V.PASS, "归档 change 不追溯决策门禁")


class NewChangeAutoInitTests(unittest.TestCase):
    """D9：osw new 自动初始化决策门禁。"""

    def test_new_autoinits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "repo"
            target.mkdir()
            proc = run_osw("new", "--target", str(target), "--name", "demo",
                           "--title", "演示", cwd=target)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            cfg = target / "openspec" / "changes" / "demo" / ".flow" / "decision-gate.json"
            self.assertTrue(cfg.is_file(), "osw new 必须写出 .flow/decision-gate.json")
            payload = json.loads(cfg.read_text(encoding="utf-8"))
            self.assertTrue(payload["enabled"])
            self.assertEqual(payload["phase_requirements_mode"], "all")


class TamperTests(GateCase):
    """D10：决策记录被篡改即失效。"""

    def test_tampered_blocks(self) -> None:
        approve_phase(self.change, "0")
        store_dir = self.change / ".decisions"
        records = sorted(store_dir.rglob("*.json"))
        self.assertTrue(records, "应当存在决策记录")
        record = records[0]
        data = json.loads(record.read_text(encoding="utf-8"))
        self.assertEqual(data["decision_level"], "L3")
        # 真篡改：把 L3 降为 L1 以绕过 trust 要求，但不改 record_sha256。
        data["decision_level"] = "L1"
        record.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

        with self.assertRaises(S.StateError) as ctx:
            S.require_decisions_ok(self.change, "0")
        self.assertIn("篡改", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
