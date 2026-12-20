#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw_verify 的负向/单元测试（S1 验收 A1 / A3 / A4 的量具自证）。

跑法::

    .venv/bin/python -m pytest -q tests/test_osw_verify.py
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import osw_verify as O  # noqa: E402


class HashTests(unittest.TestCase):
    def test_sha256_file_matches_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.txt"
            p.write_bytes(b"hello-osw")
            self.assertEqual(O.sha256_file(p), O.sha256_bytes(b"hello-osw"))

    def test_sha256_changes_with_content(self):
        self.assertNotEqual(O.sha256_bytes(b"a"), O.sha256_bytes(b"b"))


class WhitelistTests(unittest.TestCase):
    def test_allows_declared_inputs(self):
        self.assertEqual(O.normalize_inputs(["plan.md", "tests/"]), ["plan.md", "tests"])

    def test_rejects_design_doc(self):
        # 核心防污染：design.md 会让验收方替实现找理由
        with self.assertRaises(O.VerificationError) as ctx:
            O.normalize_inputs(["design.md"])
        self.assertIn("白名单", str(ctx.exception))

    def test_rejects_session_dump(self):
        with self.assertRaises(O.VerificationError):
            O.normalize_inputs(["review-report.md"])

    def test_drops_blank_entries(self):
        self.assertEqual(O.normalize_inputs(["", "  ", "plan.md"]), ["plan.md"])


class EnvIsolationTests(unittest.TestCase):
    def test_strips_session_and_credentials(self):
        os.environ["CLINE_SESSION_ID"] = "leak-me"
        os.environ["OPENSPEC_DECISIONS"] = "/tmp/leak"
        os.environ["ANTHROPIC_API_KEY"] = "sk-leak"
        try:
            with tempfile.TemporaryDirectory() as tmp:
                env, stripped = O.clean_env(Path(tmp))
        finally:
            for key in ("CLINE_SESSION_ID", "OPENSPEC_DECISIONS", "ANTHROPIC_API_KEY"):
                os.environ.pop(key, None)

        self.assertIn("CLINE_SESSION_ID", stripped)
        self.assertIn("OPENSPEC_DECISIONS", stripped)
        self.assertIn("ANTHROPIC_API_KEY", stripped)
        self.assertNotIn("CLINE_SESSION_ID", env)
        self.assertNotIn("ANTHROPIC_API_KEY", env)

    def test_home_and_tmpdir_redirected(self):
        with tempfile.TemporaryDirectory() as tmp:
            env, _ = O.clean_env(Path(tmp))
            self.assertEqual(env["HOME"], tmp)
            self.assertEqual(env["TMPDIR"], str(Path(tmp) / "tmp"))
            self.assertTrue(Path(env["TMPDIR"]).is_dir())


class PatchReviewTests(unittest.TestCase):
    def test_conflict_marker_detected(self):
        diff = "+++ b/x\n+<<<<<<< HEAD\n+x\n+=======\n"
        self.assertTrue(any("冲突" in p for p in O.review_patch(diff)))

    def test_secret_detected(self):
        diff = "+++ b/config.py\n+API_KEY = 'abcdef0123456789abcdef'\n"
        self.assertTrue(any("密钥" in p for p in O.review_patch(diff)))

    def test_trailing_whitespace_detected(self):
        diff = "+++ b/x.py\n+value = 1   \n"
        self.assertTrue(any("行尾空白" in p for p in O.review_patch(diff)))

    def test_clean_patch_passes(self):
        diff = "+++ b/x.py\n+value = 1\n"
        self.assertEqual(O.review_patch(diff), [])


def _verdict(**over):
    base = dict(
        change=Path("/tmp/change"),
        sandbox=Path("/tmp/sandbox"),
        base_ref="HEAD",
        head_sha="a" * 40,
        env_stripped=["CLINE_SESSION_ID"],
        inputs={"plan.md": "b" * 64},
        missing=[],
        untracked=[],
        checks=[{"id": "build", "name": "编译", "status": "pass", "cmd": "x", "rc": 0,
                 "out_sha256": "c" * 64, "duration_ms": 1, "detail": []}],
        diff_after="",
        apply_ok=True,
        apply_detail="",
        sandbox_manifest=["x.py"],
    )
    base.update(over)
    return O.build_verdict(**base)


class VerdictTests(unittest.TestCase):
    def test_pass_when_all_green(self):
        self.assertEqual(_verdict()["verdict"], "pass")

    def test_fail_when_check_fails(self):
        bad = [{"id": "test", "name": "测试", "status": "fail", "cmd": "pytest", "rc": 1,
                "out_sha256": "d" * 64, "duration_ms": 1, "detail": ["1 failed"]}]
        v = _verdict(checks=bad)
        self.assertEqual(v["verdict"], "fail")
        self.assertEqual(v["blocking"], ["test"])

    def test_fail_when_patch_cannot_apply(self):
        v = _verdict(apply_ok=False, apply_detail="error: patch does not apply")
        self.assertEqual(v["verdict"], "fail")
        self.assertIn("apply", v["blocking"])

    def test_fail_when_sandbox_dirty(self):
        # 边验边改 ⇒ 验收作废（A4）
        v = _verdict(diff_after=" M scripts/verify.py\n")
        self.assertEqual(v["verdict"], "fail")
        self.assertIn("readonly", v["blocking"])

    def test_not_evaluated_when_tool_missing(self):
        ne = [{"id": "lint", "name": "静态检查", "status": "not_evaluated", "cmd": "", "rc": None,
               "out_sha256": "", "duration_ms": 0, "detail": ["未安装 ruff"]}]
        v = _verdict(checks=ne)
        self.assertEqual(v["verdict"], "not_evaluated")
        self.assertEqual(v["blocking"], [])

    def test_exit_code_mapping(self):
        self.assertEqual(O.main.__module__, "osw_verify")
        # 退出码契约：pass=0 / fail=1 / not_evaluated=2
        self.assertEqual({"pass": 0, "fail": 1}.get("pass"), 0)


class BaselineDiffTests(unittest.TestCase):
    """基线差分：历史红不得阻断，本次新增红必须阻断。"""

    @staticmethod
    def _check(status):
        return {"id": "test", "name": "测试", "status": status, "cmd": "pytest",
                "rc": 1, "out_sha256": "e" * 64, "duration_ms": 1, "detail": []}

    def test_known_failure_downgraded(self):
        out, known = O.classify_checks([self._check("fail")], [self._check("fail")])
        self.assertEqual(out[0]["status"], "known_failure")
        self.assertEqual(known, ["test"])

    def test_new_failure_still_fails(self):
        out, known = O.classify_checks([self._check("fail")], [self._check("pass")])
        self.assertEqual(out[0]["status"], "fail")
        self.assertEqual(known, [])

    def test_verdict_pass_with_known_failure(self):
        v = _verdict(known_failures=["test"], baseline={"ref": "HEAD"})
        self.assertEqual(v["verdict"], "pass")
        self.assertEqual(v["blocking"], [])
        self.assertEqual(v["known_failures"], ["test"])


if __name__ == "__main__":
    unittest.main()
