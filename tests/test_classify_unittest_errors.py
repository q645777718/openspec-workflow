"""Offline unittest ERROR/FAIL classifier: no test execution, no verdict change."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import classify_unittest_errors as C  # noqa: E402


def block(kind, test, trace):
    return C.parse_blocks(f"{kind}: {test} (mod.Cls.test)\n" + "\n".join(trace))


class ClassifierTests(unittest.TestCase):
    def test_fcntl_import_is_platform(self):
        rows = block("ERROR", "test_a", [
            "Traceback (most recent call last):",
            '  File "/x/tests/test_a.py", line 1, in <module>',
            "ModuleNotFoundError: No module named 'fcntl'",
            "----------------------------------------------------------------------",
        ])
        self.assertEqual(len(rows), 1)
        self.assertEqual(C.classify(rows[0])["category"], "env:platform")

    def test_git_failure_is_environment(self):
        rows = block("ERROR", "test_b", [
            "Traceback (most recent call last):",
            '  File "/x/tests/test_b.py", line 2, in test_b',
            '    subprocess.run(["git", "-C", str(self.target), "init"], check=True)',
            "FileNotFoundError: [Errno 2] No such file or directory: 'git'",
            "----------------------------------------------------------------------",
        ])
        self.assertEqual(C.classify(rows[0])["category"], "env:git")

    def test_assertion_in_product_script_is_code_candidate(self):
        rows = block("FAIL", "test_c", [
            "Traceback (most recent call last):",
            '  File "/x/scripts/wf/code_assets.py", line 10, in verify',
            "AssertionError: expected true",
            "----------------------------------------------------------------------",
        ])
        self.assertEqual(C.classify(rows[0])["category"], "code-candidate")

    def test_not_evaluated_is_gate(self):
        rows = block("ERROR", "test_d", [
            "wf.errors.NotEvaluated: missing evidence",
            "----------------------------------------------------------------------",
        ])
        self.assertEqual(C.classify(rows[0])["category"], "gate:not-evaluated")

    def test_assertion_mentioning_env_word_stays_code(self):
        rows = block("FAIL", "test_e", [
            "Traceback (most recent call last):",
            '  File "/x/scripts/wf/thing.py", line 3, in check',
            'AssertionError: docker tag missing in manifest',
            "----------------------------------------------------------------------",
        ])
        self.assertEqual(C.classify(rows[0])["category"], "code-candidate")

    def test_empty_log_has_no_blocks(self):
        self.assertEqual(C.parse_blocks("Ran 1 test in 0.1s\nOK\n"), [])


if __name__ == "__main__":
    unittest.main()
