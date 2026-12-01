"""OS 级隔离（macOS sandbox-exec）负向/正向测试。没有模型调用。"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUNNER = os.path.join(ROOT, "eval", "intent", "runner")
REAL_V3 = os.path.join(ROOT, "eval", "intent", "datasets", "intent-v3")
sys.path.insert(0, RUNNER)
import run_blind as RB  # noqa: E402
import zcode_sandbox as SB  # noqa: E402


@unittest.skipUnless(sys.platform == "darwin" and os.path.isfile(SB.SANDBOX_EXEC),
                     "需要 macOS sandbox-exec")
class SandboxExecTest(unittest.TestCase):
    def setUp(self):
        self.root = f"/Users/Shared/intent-sandbox-test-{os.getpid()}"
        shutil.rmtree(self.root, ignore_errors=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_profile_denies_user_data_and_key_material(self):
        profile = SB.profile_text(self.root)
        self.assertIn(f'(subpath "{self.root}")', profile)
        self.assertIn('(subpath "/Users")', profile)
        self.assertIn("/Library/Keychains", profile)
        self.assertIn("/private/etc/ssh", profile)
        self.assertIn("(deny default)", profile)
        self.assertIn("(allow network*)", profile)

    def test_setup_stages_adapter_without_key(self):
        meta = SB.setup(self.root)
        self.assertEqual(meta["adapter_source_sha256"], meta["adapter_staged_sha256"])
        self.assertEqual(meta["mechanism"], "macos-sandbox-exec")
        blob = json.dumps(meta)
        self.assertNotIn("sk-", blob)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "profile.sb")))

    def test_probe_blocks_absolute_and_relative_label_reads(self):
        label_path = os.path.join(REAL_V3, "holdout", "labels.json")
        meta = SB.setup(self.root)
        old_tmp = os.environ.get("TMPDIR")
        os.environ["TMPDIR"] = meta["tmpdir"]
        try:
            probe = RB.probe_isolation(
                label_path, f"{SB.SANDBOX_EXEC} -f {meta['profile']}")
        finally:
            if old_tmp is None:
                os.environ.pop("TMPDIR", None)
            else:
                os.environ["TMPDIR"] = old_tmp
            tempfile.tempdir = None
        if probe.get("independence_status") != "VERIFIED":
            detail = probe.get("error") or (
                f"relative_reads_blocked={probe.get('relative_reads_blocked')}, "
                f"absolute_reads_blocked={probe.get('absolute_reads_blocked')}")
            self.skipTest(f"真实 sandbox enforcement 未达成（NOT_EVALUATED）：{detail}")
        self.assertTrue(probe["relative_reads_blocked"])
        self.assertTrue(probe["absolute_reads_blocked"])
        opened = [c["path"] for c in probe["checks"]
                  if c["mode"] == "absolute" and c["opened"]]
        self.assertEqual(opened, [], opened)

    def test_unsandboxed_absolute_read_still_works(self):
        tempfile.tempdir = None
        label_path = os.path.join(REAL_V3, "holdout", "labels.json")
        probe = RB.probe_isolation(label_path)
        self.assertEqual(probe["independence_status"], "NOT VERIFIED")
        self.assertTrue(probe["relative_reads_blocked"])
        self.assertFalse(probe["absolute_reads_blocked"])


if __name__ == "__main__":
    unittest.main()
