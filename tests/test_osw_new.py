#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw_new / legacy freeze 测试（S5 验收：3 文件脚手架 + 只读冻结可检出）。

跑法::

    .venv/bin/python -m pytest -q tests/test_osw_new.py
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import osw_new as N  # noqa: E402
import osw_state as S  # noqa: E402


class NewChangeTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.target = Path(self._tmp.name) / "repo"
        (self.target / "openspec" / "changes").mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def test_creates_exactly_three_human_files(self):
        N.create(self.target, "csv-paging", "CSV 导出分页")
        change = self.target / "openspec" / "changes" / "csv-paging"
        names = sorted(p.name for p in change.glob("*.md"))
        self.assertEqual(names, ["design.md", "issue.md", "plan.md"])

    def test_state_initialised(self):
        N.create(self.target, "csv-paging", "CSV 导出分页")
        change = self.target / "openspec" / "changes" / "csv-paging"
        state = S.load(change)
        self.assertEqual(state["schema"], "osw.state.v1")
        self.assertIsNone(state["current"])

    def test_title_injected(self):
        N.create(self.target, "csv-paging", "CSV 导出分页")
        issue = (self.target / "openspec" / "changes" / "csv-paging" / "issue.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("CSV 导出分页", issue)

    def test_plan_has_dod_and_negative_cases(self):
        N.create(self.target, "csv-paging", "CSV 导出分页")
        plan = (self.target / "openspec" / "changes" / "csv-paging" / "plan.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Definition of Done", plan)
        self.assertIn("反向用例", plan)

    def test_refuses_existing(self):
        N.create(self.target, "csv-paging", "CSV 导出分页")
        with self.assertRaises(S.StateError):
            N.create(self.target, "csv-paging", "CSV 导出分页")

    def test_force_overwrites(self):
        N.create(self.target, "csv-paging", "v1")
        N.create(self.target, "csv-paging", "v2", force=True)
        issue = (self.target / "openspec" / "changes" / "csv-paging" / "issue.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("v2", issue)

    def test_cli_scaffolds_plain_repo(self):
        """普通目录不再被拒：自动补最小骨架（README 首屏命令要能直接跑）。"""
        bare = Path(self._tmp.name) / "bare"
        bare.mkdir()
        self.assertEqual(N.main(["--target", str(bare), "--name", "x"]), 0)
        self.assertTrue((bare / "openspec" / "changes" / "x" / "issue.md").is_file())
        self.assertTrue((bare / "openspec" / "config.yaml").is_file())


class LegacyFreezeTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.target = Path(self._tmp.name) / "repo"
        (self.target / "openspec" / "changes").mkdir(parents=True)
        N.create(self.target, "old-change", "旧改")
        self.change = self.target / "openspec" / "changes" / "old-change"

    def tearDown(self):
        self._tmp.cleanup()

    def test_freeze_records_artifacts(self):
        payload = S.freeze(self.change, reason="旧模板只读")
        self.assertEqual(payload["schema"], "osw.legacy.v1")
        self.assertIn("plan.md", payload["artifacts"])
        self.assertTrue((self.change / ".harness" / "legacy.json").is_file())

    def test_clean_freeze_verifies_ok(self):
        S.freeze(self.change)
        result = S.verify(self.change)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["legacy"]["drift"], [])

    def test_drift_detected_after_edit(self):
        S.freeze(self.change)
        (self.change / "plan.md").write_text("被改了", encoding="utf-8")
        result = S.verify(self.change)
        self.assertFalse(result["ok"])
        self.assertIn("legacy:plan.md", result["drift"])

    def test_missing_detected(self):
        S.freeze(self.change)
        (self.change / "design.md").unlink()
        result = S.verify(self.change)
        self.assertIn("legacy:design.md", result["missing"])

    def test_extra_file_reported_but_not_blocking(self):
        S.freeze(self.change)
        (self.change / "new-artifact.md").write_text("x", encoding="utf-8")
        result = S.verify(self.change)
        self.assertIn("new-artifact.md", result["legacy"]["extra"])
        self.assertTrue(result["ok"], "新增产物只提示，不阻断")

    def test_harness_dir_not_recorded(self):
        S.freeze(self.change)
        payload = json.loads((self.change / ".harness" / "legacy.json").read_text(encoding="utf-8"))
        self.assertFalse(any(k.startswith(".harness") for k in payload["artifacts"]))

    def test_cli_freeze(self):
        self.assertEqual(
            S.main(["freeze", "--change", str(self.change), "--reason", "只读"]), 0
        )
        self.assertEqual(S.main(["verify", "--change", str(self.change)]), 0)


if __name__ == "__main__":
    unittest.main()
