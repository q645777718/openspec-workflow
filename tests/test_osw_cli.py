#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw 命令面的单元 + 集成测试（S3 验收：分级不重不漏、退出码可信）。

跑法::

    .venv/bin/python -m pytest -q tests/test_osw_cli.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import osw  # noqa: E402


def _result(status: str) -> dict:
    return {
        "id": "build",
        "name": "编译",
        "status": status,
        "cmd": "python -m compileall",
        "rc": 0 if status == "pass" else 1,
        "out_sha256": "a" * 64,
        "duration_ms": 1,
        "detail": [],
    }


class ProfileTests(unittest.TestCase):
    def test_profiles_are_nested(self):
        fast, core, full = (set(osw.PROFILES[k]) for k in ("fast", "core", "full"))
        self.assertTrue(fast < core < full, "fast ⊂ core ⊂ full 必须成立")

    def test_fast_has_no_slow_test(self):
        # fast 是提交前自检，不能包含全量测试
        self.assertNotIn("test", osw.PROFILES["fast"])

    def test_core_includes_test(self):
        self.assertIn("test", osw.PROFILES["core"])

    def test_all_profiles_are_known_checks(self):
        known = set(osw.O.CHECK_SPECS) | {"diff-review"}
        for name, checks in osw.PROFILES.items():
            unknown = set(checks) - known
            self.assertFalse(unknown, f"profile {name} 含未知检查：{unknown}")


class ExitCodeTests(unittest.TestCase):
    def test_pass(self):
        self.assertEqual(osw.exit_code([_result("pass")]), 0)

    def test_fail_wins_over_not_evaluated(self):
        self.assertEqual(
            osw.exit_code([_result("pass"), _result("not_evaluated"), _result("fail")]), 1
        )

    def test_not_evaluated_without_fail(self):
        self.assertEqual(osw.exit_code([_result("pass"), _result("not_evaluated")]), 2)

    def test_known_failure_does_not_block(self):
        self.assertEqual(osw.exit_code([_result("known_failure"), _result("pass")]), 0)

    def test_empty_is_pass(self):
        self.assertEqual(osw.exit_code([]), 0)


class ParserTests(unittest.TestCase):
    def test_check_defaults_to_core(self):
        parser_args = ["check"]
        # 只验证解析，不执行：直接调用 argparse 的默认值
        import argparse

        captured = {}
        orig = osw.cmd_check
        try:
            osw.cmd_check = lambda a: captured.update(vars(a)) or 0  # type: ignore[assignment]
            osw.main(parser_args)
        finally:
            osw.cmd_check = orig  # type: ignore[assignment]
        self.assertEqual(captured["profile"], "core")

    def test_rejects_unknown_profile(self):
        with self.assertRaises(SystemExit):
            osw.main(["check", "--profile", "turbo"])


class AllowlistTests(unittest.TestCase):
    """人工白名单：只降级已知红，不隐藏、不误伤。"""

    def test_allowed_failure_downgraded(self):
        results = [_result("fail")]
        known = osw.apply_allowlist(results, {"build"})
        self.assertEqual(results[0]["status"], "known_failure")
        self.assertEqual(known, ["build"])
        self.assertEqual(osw.exit_code(results), 0)

    def test_unlisted_failure_still_blocks(self):
        results = [_result("fail")]
        osw.apply_allowlist(results, {"test"})
        self.assertEqual(results[0]["status"], "fail")
        self.assertEqual(osw.exit_code(results), 1)

    def test_allowlist_does_not_touch_pass(self):
        results = [_result("pass")]
        self.assertEqual(osw.apply_allowlist(results, {"build"}), [])
        self.assertEqual(results[0]["status"], "pass")


class IntegrationTests(unittest.TestCase):
    """真跑 fast profile：确认能出 JSON、退出码在契约内、耗时可接受。"""

    def test_fast_profile_runs(self):
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "osw.py"), "check",
             "--profile", "fast", "--json"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=300,
        )
        self.assertIn(proc.returncode, (0, 1, 2), proc.stderr[-800:])
        data = json.loads(proc.stdout)
        self.assertEqual(data["schema"], "osw.check.v1")
        self.assertEqual(data["profile"], "fast")
        ids = {c["id"] for c in data["checks"]}
        self.assertEqual(ids, {"build", "specs", "deps", "diff-review"})
        self.assertLess(
            sum(c["duration_ms"] for c in data["checks"]), 60_000, "fast 必须 < 60s"
        )


if __name__ == "__main__":
    unittest.main()
