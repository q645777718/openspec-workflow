#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环境缺口 ≠ 代码红：目标仓有测试、但解释器没装 pytest 时必须如实 not_evaluated。

历史行为：`_check_test` 直接构造 `-m pytest`，缺运行器时得到 `No module named pytest`
→ rc=1 → 判 `test` 失败（exit 1）。这既误导（像是代码测试没过），又不可行动。
现在：`not_evaluated` + 安装命令，退出码 2（无 FAIL 但未评估）。
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import osw_verify as O  # noqa: E402


class TestRunnerAvailabilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        (self.repo / "tests").mkdir()
        (self.repo / "tests" / "test_ok.py").write_text(
            "def test_ok():\n    assert True\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_pytest_is_not_evaluated_not_fail(self):
        with mock.patch.object(O, "_pytest_available", return_value=False):
            results = O.run_checks(self.repo, {}, sys.executable, ["test"], "", 60)
        self.assertEqual(len(results), 1)
        row = results[0]
        self.assertEqual(row["status"], "not_evaluated", row)
        self.assertIsNone(row["rc"])
        self.assertTrue(any("requirements-dev.txt" in d for d in row["detail"]), row["detail"])

    def test_missing_pytest_still_counts_as_applicable(self):
        """有 tests/ 就是「适用」，只是运行器缺失 —— 不能当结构不适用静默剔除。"""
        with mock.patch.object(O, "_pytest_available", return_value=False):
            self.assertTrue(O.applicable(self.repo, "test"))
            self.assertIn("test", O.filter_profile(self.repo, ["build", "test"]))

    def test_no_tests_dir_is_structurally_inapplicable(self):
        (self.repo / "tests" / "test_ok.py").unlink()
        (self.repo / "tests").rmdir()
        self.assertFalse(O.applicable(self.repo, "test"))
        self.assertNotIn("test", O.filter_profile(self.repo, ["build", "test"]))

    def test_available_checks_includes_test_with_tests_dir(self):
        with mock.patch.object(O, "_pytest_available", return_value=False):
            self.assertIn("test", O.available_checks(self.repo))


if __name__ == "__main__":
    unittest.main(verbosity=2)
