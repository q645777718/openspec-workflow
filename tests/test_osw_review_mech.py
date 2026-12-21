#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""内置机械评审器的判据回归。

它替代了此前「没接 --reviewer-cmd 就恒 not_evaluated」的默认路径，因此必须证明
**它真的会判红**（否则等于把门禁变成橡皮章）。
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import osw_review_mech as M  # noqa: E402

CLEAN = """diff --git a/calc.py b/calc.py
--- a/calc.py
+++ b/calc.py
@@ -1,2 +1,3 @@
 def add(a, b):
+    total = a + b
     return a + b
"""


class MechReviewTests(unittest.TestCase):
    def test_clean_diff_passes_but_declares_coverage(self):
        out = M.review_packet({"dod": "- D1", "diff": CLEAN})
        self.assertEqual(out["verdict"], "pass", out)
        self.assertFalse(out["blocking"])
        self.assertTrue(any("未覆盖" in n for n in out["notes"]),
                        "必须声明未覆盖语义质量，不能让人误以为全审过")

    def test_conflict_marker_blocks_with_locatable_evidence(self):
        out = M.review_packet({"dod": "- D1", "diff": CLEAN + "+<<<<<<< HEAD\n"})
        self.assertEqual(out["verdict"], "return")
        self.assertTrue(out["blocking"])
        self.assertTrue(out["blocking"][0]["evidence"].startswith("calc.py:"))

    def test_debug_leftover_blocks(self):
        for added in ("+    breakpoint()\n", "+    pdb.set_trace()\n", "+import pdb\n"):
            out = M.review_packet({"dod": "- D1", "diff": CLEAN + added})
            self.assertEqual(out["verdict"], "return", added)

    def test_secret_blocks(self):
        out = M.review_packet({"dod": "- D1", "diff": CLEAN + '+KEY = "AKIAABCDEFGHIJKLMNOP"\n'})
        self.assertEqual(out["verdict"], "return")
        self.assertEqual(out["blocking"][0]["id"], "secret-1")

    def test_test_removal_without_addition_blocks(self):
        diff = """diff --git a/tests/test_x.py b/tests/test_x.py
--- a/tests/test_x.py
+++ b/tests/test_x.py
@@ -1,2 +0,0 @@
-def test_x():
-    assert True
"""
        out = M.review_packet({"dod": "- D1", "diff": diff})
        self.assertEqual(out["verdict"], "return")
        self.assertEqual(out["blocking"][0]["id"], "test-removal-1")
        self.assertIn("tests/test_x.py", out["blocking"][0]["evidence"])

    def test_binary_patch_blocks(self):
        out = M.review_packet({"dod": "- D1", "diff": CLEAN + "GIT binary patch\n"})
        self.assertEqual(out["verdict"], "return")

    def test_todo_is_note_not_blocker(self):
        out = M.review_packet({"dod": "- D1", "diff": CLEAN + "+    # TODO: 补边界\n"})
        self.assertEqual(out["verdict"], "pass")
        self.assertTrue(any("TODO" in n for n in out["notes"]))

    def test_cli_contract_stdin_stdout(self):
        """同一份 JSON 契约可当独立 --reviewer-cmd 用。"""
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "osw_review_mech.py")],
            input=json.dumps({"dod": "- D1", "diff": CLEAN}), capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "pass")


class MechViaReviewCliTests(unittest.TestCase):
    """osw review check 不给 --reviewer-cmd 时应默认走内置机械评审。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        (self.repo / "openspec" / "changes" / "demo").mkdir(parents=True)
        change = self.repo / "openspec" / "changes" / "demo"
        (change / ".openspec.yaml").write_text("name: demo\nstatus: aligned\n", encoding="utf-8")
        (change / "plan.md").write_text(
            "# Plan\n\n## Definition of Done（每条必须可判定）\n\n"
            "| id | Given | When | Then | 验证命令 |\n"
            "|----|-------|------|------|----------|\n"
            "| D1 | x | y | z | `pytest -q` |\n", encoding="utf-8")
        self.change = change
        self.diff = Path(self.tmp.name) / "d.patch"

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, diff_text: str):
        self.diff.write_text(diff_text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "osw.py"), "review", "check",
             "--repo", str(self.repo), "--change", "demo", "--diff", str(self.diff)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    def test_default_is_builtin_and_writes_review_md(self):
        proc = self._run(CLEAN)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        text = (self.change / "review.md").read_text(encoding="utf-8")
        self.assertIn("内置机械评审", text)
        self.assertIn("## 结论", text)

    def test_default_builtin_can_fail(self):
        proc = self._run(CLEAN + "+<<<<<<< HEAD\n")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        text = (self.change / "review.md").read_text(encoding="utf-8")
        self.assertIn("return", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
