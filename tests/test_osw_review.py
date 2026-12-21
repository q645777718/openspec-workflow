#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw_review 冷评审协议测试（S2 验收：零继承 / 白名单 / 结论可核）。

跑法::

    .venv/bin/python -m pytest -q tests/test_osw_review.py
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import osw_review as R  # noqa: E402

STUB = REPO_ROOT / "scripts" / "osw_reviewer_stub.py"

DIFF = (
    "diff --git a/scripts/x.py b/scripts/x.py\n"
    "--- a/scripts/x.py\n"
    "+++ b/scripts/x.py\n"
    "@@ -1 +1 @@\n"
    "-old\n"
    "+new\n"
)


class PacketTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.change = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_packet_contains_only_dod_and_diff(self):
        (self.change / "plan.md").write_text("# DoD\n- 分页边界\n", encoding="utf-8")
        packet = R.build_packet(self.change, DIFF)
        self.assertEqual(
            set(packet),
            {"schema", "dod", "diff", "diff_truncated", "dod_present", "dod_has_items"},
        )
        self.assertTrue(packet["dod_present"])
        self.assertIn("分页边界", packet["dod"])

    def test_packet_has_no_design_or_history(self):
        # 防污染：design.md / review.md / 会话历史一律不得进入评审包
        (self.change / "design.md").write_text("SECRET-DESIGN", encoding="utf-8")
        (self.change / "review.md").write_text("SECRET-REVIEW", encoding="utf-8")
        blob = json.dumps(R.build_packet(self.change, DIFF), ensure_ascii=False)
        self.assertNotIn("SECRET-DESIGN", blob)
        self.assertNotIn("SECRET-REVIEW", blob)

    def test_missing_plan_marks_absent(self):
        packet = R.build_packet(self.change, DIFF)
        self.assertFalse(packet["dod_present"])
        self.assertEqual(packet["dod"], "")

    def test_diff_truncated_flag(self):
        packet = R.build_packet(self.change, "x" * 200, max_diff=100)
        self.assertTrue(packet["diff_truncated"])
        self.assertEqual(len(packet["diff"]), 100)


class ChangedPathsTests(unittest.TestCase):
    def test_parses_both_sides(self):
        paths = R.changed_paths(DIFF)
        self.assertEqual(paths, {"scripts/x.py"})

    def test_ignores_dev_null(self):
        diff = "--- /dev/null\n+++ b/new.py\n"
        self.assertEqual(R.changed_paths(diff), {"new.py"})


class ResponseValidationTests(unittest.TestCase):
    allowed = {"scripts/x.py"}

    def test_valid_pass(self):
        obj, problems = R.validate_response('{"verdict":"pass","blocking":[]}', self.allowed)
        self.assertEqual(problems, [])
        self.assertEqual(obj["verdict"], "pass")

    def test_valid_return(self):
        raw = json.dumps(
            {
                "verdict": "return",
                "blocking": [{"id": "R1", "why": "缺边界", "evidence": "scripts/x.py:1"}],
            }
        )
        obj, problems = R.validate_response(raw, self.allowed)
        self.assertEqual(problems, [])
        self.assertEqual(obj["verdict"], "return")

    def test_pass_with_blocking_is_contradiction(self):
        raw = json.dumps(
            {"verdict": "pass", "blocking": [{"id": "R1", "why": "x", "evidence": "scripts/x.py:1"}]}
        )
        _, problems = R.validate_response(raw, self.allowed)
        self.assertTrue(any("自相矛盾" in p for p in problems))

    def test_return_without_blocking_is_contradiction(self):
        _, problems = R.validate_response('{"verdict":"return","blocking":[]}', self.allowed)
        self.assertTrue(any("自相矛盾" in p for p in problems))

    def test_fabricated_evidence_rejected(self):
        raw = json.dumps(
            {
                "verdict": "return",
                "blocking": [{"id": "R1", "why": "x", "evidence": "src/ghost.py:9"}],
            }
        )
        _, problems = R.validate_response(raw, self.allowed)
        self.assertTrue(any("编造" in p for p in problems))

    def test_non_json_rejected(self):
        _, problems = R.validate_response("not json", self.allowed)
        self.assertTrue(any("JSON" in p for p in problems))

    def test_non_object_rejected(self):
        _, problems = R.validate_response("[1,2]", self.allowed)
        self.assertTrue(any("对象" in p for p in problems))


class ReviewerProcessTests(unittest.TestCase):
    """真起子进程跑桩，验证 stdin/stdout 契约与隔离环境。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self._tmp.name)
        self.change = self.cwd
        (self.change / "plan.md").write_text("# DoD\n- 分页\n", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def _cmd(self, *extra: str) -> str:
        return f'"{sys.executable}" "{STUB}" ' + " ".join(extra)

    def test_stub_pass(self):
        result = R.review(
            self.change, cmd=self._cmd(), sandbox=self.cwd, env={}, diff_text=DIFF
        )
        self.assertEqual(result["status"], "pass")
        self.assertEqual(len(result["packet_sha256"]), 64)
        self.assertTrue(result["dod_present"])

    def test_stub_return_with_valid_evidence(self):
        result = R.review(
            self.change,
            cmd=self._cmd("--verdict", "return", "--evidence", "scripts/x.py:3"),
            sandbox=self.cwd,
            env={},
            diff_text=DIFF,
        )
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any("退回" in d for d in result["detail"]))

    def test_stub_return_with_fabricated_evidence(self):
        result = R.review(
            self.change,
            cmd=self._cmd("--verdict", "return", "--evidence", "src/ghost.py:1"),
            sandbox=self.cwd,
            env={},
            diff_text=DIFF,
        )
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any("编造" in d for d in result["detail"]))


if __name__ == "__main__":
    unittest.main()
