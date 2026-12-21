#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw_state 状态机测试（S4 验收：不可跳步 / 缺产物拒绝 / 漂移可检出）。

跑法::

    .venv/bin/python -m pytest -q tests/test_osw_state.py
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_state as S  # noqa: E402
from gate_fixture import approve_phase  # noqa: E402


class StateTestBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.change = Path(self._tmp.name) / "demo-change"
        self.change.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name: str, text: str = "x") -> None:
        (self.change / name).write_text(text, encoding="utf-8")


class InitTests(StateTestBase):
    def test_init_creates_state(self):
        S.init(self.change)
        self.assertTrue(S.state_path(self.change).is_file())
        state = S.load(self.change)
        self.assertEqual(state["schema"], "osw.state.v1")
        self.assertIsNone(state["current"])

    def test_init_twice_rejected(self):
        S.init(self.change)
        with self.assertRaises(S.StateError):
            S.init(self.change)

    def test_init_force_resets(self):
        S.init(self.change)
        self.write("issue.md")
        S.advance(self.change, "S0")
        S.init(self.change, force=True)
        self.assertIsNone(S.load(self.change)["current"])

    def test_load_before_init(self):
        with self.assertRaises(S.StateError):
            S.load(self.change)


class AdvanceTests(StateTestBase):
    def test_missing_artifact_rejected(self):
        S.init(self.change)
        with self.assertRaises(S.StateError) as ctx:
            S.advance(self.change, "S0")
        self.assertIn("issue.md", str(ctx.exception))

    def test_skip_phase_rejected(self):
        S.init(self.change)
        self.write("plan.md")
        with self.assertRaises(S.StateError) as ctx:
            S.advance(self.change, "S1")  # 未过 S0
        self.assertIn("跳步", str(ctx.exception))

    def test_advance_records_hash(self):
        S.init(self.change)
        self.write("issue.md", "需求：CSV 导出分页")
        state = S.advance(self.change, "S0")
        entry = state["phases"]["S0"]
        self.assertEqual(entry["status"], "pass")
        self.assertEqual(len(entry["artifacts"]["issue.md"]["sha256"]), 64)
        self.assertEqual(state["current"], "S0")

    def test_backward_rejected(self):
        S.init(self.change)
        self.write("issue.md")
        S.advance(self.change, "S0")
        with self.assertRaises(S.StateError):
            S.advance(self.change, "S0")

    def test_unknown_phase_rejected(self):
        S.init(self.change)
        with self.assertRaises(S.StateError):
            S.advance(self.change, "S9")

    def test_full_chain(self):
        S.init(self.change)
        artifacts = ["issue.md", "plan.md", "design.md", "review.md",
                     "checks.json", "verdict.json", "MANIFEST.json"]
        for phase, name in zip(S.PHASES, artifacts):
            if name == "verdict.json":
                # S5 门槛：verdict 必须可解析且不是 fail（与 ship 口径一致）
                self.write(name, '{"verdict": "pass", "checks": []}')
            else:
                self.write(name, f"{phase} content")
            S.advance(self.change, phase)
        state = S.load(self.change)
        self.assertEqual(state["current"], "S6")
        self.assertEqual(len(state["history"]), 7)

    def test_terminal_phase_rejected(self):
        S.init(self.change)
        artifacts = ["issue.md", "plan.md", "design.md", "review.md",
                     "checks.json", "verdict.json", "MANIFEST.json"]
        for phase, name in zip(S.PHASES, artifacts):
            if name == "verdict.json":
                # S5 门槛：verdict 必须可解析且不是 fail（与 ship 口径一致）
                self.write(name, '{"verdict": "pass", "checks": []}')
            else:
                self.write(name, f"{phase} content")
            S.advance(self.change, phase)
        with self.assertRaises(S.StateError):
            S.advance(self.change, "S6", force=True)


class VerifyTests(StateTestBase):
    def _pass_s0(self):
        S.init(self.change)
        self.write("issue.md", "v1")
        S.advance(self.change, "S0")

    def test_clean_verify_ok(self):
        self._pass_s0()
        result = S.verify(self.change)
        self.assertTrue(result["ok"])
        self.assertEqual(result["drift"], [])

    def test_drift_detected(self):
        self._pass_s0()
        self.write("issue.md", "v2-tampered")
        result = S.verify(self.change)
        self.assertFalse(result["ok"])
        self.assertEqual(result["drift"], ["S0:issue.md"])

    def test_missing_detected(self):
        self._pass_s0()
        (self.change / "issue.md").unlink()
        result = S.verify(self.change)
        self.assertFalse(result["ok"])
        self.assertEqual(result["missing"], ["S0:issue.md"])

    def test_verify_before_any_phase(self):
        S.init(self.change)
        result = S.verify(self.change)
        self.assertTrue(result["ok"])
        self.assertEqual(result["phases_passed"], [])


class ShowTests(StateTestBase):
    def test_rows_cover_all_phases(self):
        S.init(self.change)
        self.write("issue.md")
        S.advance(self.change, "S0")
        shown = S.show(self.change)
        self.assertEqual([r["phase"] for r in shown["rows"]], S.PHASES)
        statuses = {r["phase"]: r["status"] for r in shown["rows"]}
        self.assertEqual(statuses["S0"], "pass")
        self.assertEqual(statuses["S1"], "pending")


class CliTests(StateTestBase):
    def test_cli_init_advance_verify(self):
        base = str(self.change)
        self.assertEqual(S.main(["init", "--change", base]), 0)
        self.write("issue.md", "需求")
        # HITL 硬门禁夹具：本用例验的是哈希漂移，不是决策（真实裁决见 test_hitl_hard_gate）。
        approve_phase(self.change, "0")
        self.assertEqual(S.main(["advance", "--change", base, "--phase", "S0"]), 0)
        self.assertEqual(S.main(["verify", "--change", base]), 0)
        self.write("issue.md", "被篡改")
        self.assertEqual(S.main(["verify", "--change", base]), 1)

    def test_cli_skip_returns_1(self):
        base = str(self.change)
        S.main(["init", "--change", base])
        self.write("plan.md")
        self.assertEqual(S.main(["advance", "--change", base, "--phase", "S1"]), 1)

    def test_cli_show_json(self):
        base = str(self.change)
        S.main(["init", "--change", base])
        self.assertEqual(S.main(["show", "--change", base, "--json"]), 0)


if __name__ == "__main__":
    unittest.main()
