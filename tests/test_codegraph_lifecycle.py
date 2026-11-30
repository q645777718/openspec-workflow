"""CodeGraph lifecycle: consent, init, freshness sync and explicit degrade.

All tests use a fake ``codegraph`` executable injected on PATH; no network, no
real index. Positive and negative paths are both asserted.
"""
from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import codegraph_lifecycle as CG  # noqa: E402

FAKE = r"""#!/usr/bin/env python3
import os, sys
from pathlib import Path
args = sys.argv[1:]
ver = os.environ.get("FAKE_CG_VERSION", "1.6.2")
if not args:
    sys.exit(2)
if args[0] == "version":
    print(ver)
    sys.exit(0)
if args[0] == "status":
    if "-p" in args:
        target = Path(args[args.index("-p") + 1])
    else:
        target = Path([a for a in args[1:] if not a.startswith("-")][0])
    if (target / ".codegraph" / "fake_init").exists():
        if os.environ.get("FAKE_CG_JSON") == "1":
            print('{"initialized":true,"index":{"state":"complete","reindexRecommended":true}}')
        else:
            print("Index OK: 10 files")
        sys.exit(0)
    print("Not initialized")
    sys.exit(1)
if args[0] == "init":
    target = Path(args[-1])
    (target / ".codegraph").mkdir(parents=True, exist_ok=True)
    (target / ".codegraph" / "fake_init").write_text("1")
    with open(target / ".codegraph" / "init.log", "a") as fh:
        fh.write("init\n")
    print("initialized")
    sys.exit(0)
if args[0] == "sync":
    target = Path(args[-1])
    with open(target / ".codegraph" / "sync.log", "a") as fh:
        fh.write("sync\n")
    print("synced")
    sys.exit(0)
sys.exit(2)
"""


class LifecycleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.target = self.tmp / "target"
        self.target.mkdir()
        self.fake = self.bin / "codegraph"
        self.fake.write_text(FAKE)
        self.fake.chmod(self.fake.stat().st_mode | stat.S_IEXEC)
        self.env = mock.patch.dict(os.environ, {
            "PATH": str(self.bin) + os.pathsep + os.environ.get("PATH", ""),
            "FAKE_CG_VERSION": CG.pin_version(ROOT) or "1.6.2",
        })
        self.env.start()

    def tearDown(self):
        self.env.stop()
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_missing_tool_degrades(self):
        with mock.patch.dict(os.environ, {"PATH": str(self.tmp / "empty")}):
            out = CG.ensure(self.target, ROOT)
        self.assertEqual(out["status"], "DEGRADED")
        self.assertIn("not on PATH", out["reason"])

    def test_version_mismatch_degrades(self):
        with mock.patch.dict(os.environ, {"FAKE_CG_VERSION": "9.9.9"}):
            out = CG.ensure(self.target, ROOT)
        self.assertEqual(out["status"], "DEGRADED")
        self.assertIn("version", out["reason"].lower())

    def test_uninitialized_without_consent_blocks(self):
        out = CG.ensure(self.target, ROOT)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIn("consent", out["reason"])
        self.assertFalse((self.target / ".codegraph" / "fake_init").exists())

    def test_consent_then_init_and_reuse(self):
        CG.grant_consent(self.target, ROOT, granted_by="tester")
        first = CG.ensure(self.target, ROOT)
        self.assertEqual(first["status"], "OK")
        self.assertTrue((self.target / ".codegraph" / "fake_init").exists())
        log = (self.target / ".codegraph" / "init.log").read_text()
        self.assertEqual(log.count("init"), 1)
        second = CG.ensure(self.target, ROOT)
        self.assertEqual(second["status"], "OK")
        self.assertEqual((self.target / ".codegraph" / "init.log").read_text().count("init"), 1)

    def test_grants_consent_inline(self):
        out = CG.ensure(self.target, ROOT, granted_by="tester")
        self.assertEqual(out["status"], "OK")
        self.assertTrue(CG.has_consent(self.target, ROOT))

    def test_fingerprint_change_triggers_sync(self):
        CG.grant_consent(self.target, ROOT, granted_by="tester")
        (self.target / "a.py").write_text("print(1)\n")
        self.assertEqual(CG.ensure(self.target, ROOT)["status"], "OK")
        self.assertFalse((self.target / ".codegraph" / "sync.log").exists())
        (self.target / "a.py").write_text("print(2)\n")
        out = CG.ensure(self.target, ROOT)
        self.assertEqual(out["status"], "OK")
        self.assertTrue((self.target / ".codegraph" / "sync.log").exists())

    def test_stale_without_sync_is_reported(self):
        CG.grant_consent(self.target, ROOT, granted_by="tester")
        (self.target / "a.py").write_text("x\n")
        CG.ensure(self.target, ROOT)
        (self.target / "a.py").write_text("y\n")
        out = CG.ensure(self.target, ROOT, auto_sync=False)
        self.assertEqual(out["status"], "STALE")
        self.assertIn("auto_sync", out["reason"])

    def test_two_targets_are_isolated(self):
        other = self.tmp / "other"
        other.mkdir()
        CG.grant_consent(self.target, ROOT, granted_by="tester")
        self.assertEqual(CG.ensure(self.target, ROOT)["status"], "OK")
        out = CG.ensure(other, ROOT)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertFalse((other / ".codegraph" / "fake_init").exists())

    def test_branch_change_invalidates(self):
        import subprocess
        subprocess.run(["git", "-C", str(self.target), "init", "-q"], check=True)
        (self.target / "a.py").write_text("x=1\n")
        subprocess.run(["git", "-C", str(self.target), "add", "."], check=True)
        subprocess.run(["git", "-C", str(self.target), "-c", "user.name=t",
                        "-c", "user.email=t@e", "commit", "-qm", "init"], check=True)
        CG.grant_consent(self.target, ROOT, granted_by="tester")
        self.assertEqual(CG.ensure(self.target, ROOT)["status"], "OK")
        (self.target / "b.py").write_text("y=2\n")
        subprocess.run(["git", "-C", str(self.target), "add", "."], check=True)
        subprocess.run(["git", "-C", str(self.target), "-c", "user.name=t",
                        "-c", "user.email=t@e", "commit", "-qm", "next"], check=True)
        out = CG.ensure(self.target, ROOT, auto_sync=False)
        self.assertEqual(out["status"], "STALE")

    def test_reindex_recommended_rebuilds(self):
        with mock.patch.dict(os.environ, {"FAKE_CG_JSON": "1"}):
            out = CG.ensure(self.target, ROOT, granted_by="tester")
        self.assertEqual(out["status"], "OK")
        log = (self.target / ".codegraph" / "init.log").read_text()
        self.assertEqual(log.count("init"), 2)

    def test_init_failure_degrades(self):
        bad = self.bin / "codegraph"
        bad.write_text(FAKE.replace(
            '    (target / ".codegraph").mkdir(parents=True, exist_ok=True)',
            '    sys.exit(5)\n    (target / ".codegraph").mkdir(parents=True, exist_ok=True)'))
        bad.chmod(bad.stat().st_mode | stat.S_IEXEC)
        out = CG.ensure(self.target, ROOT, granted_by="tester")
        self.assertEqual(out["status"], "DEGRADED")
        self.assertIn("init failed", out["reason"])


if __name__ == "__main__":
    unittest.main()
