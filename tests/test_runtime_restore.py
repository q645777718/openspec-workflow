"""Runtime bundle snapshot/restore tests (clean-worktree reproducibility)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import runtime_restore as RR  # noqa: E402


class RuntimeRestoreTests(unittest.TestCase):
    def _repo(self, tmp):
        root = Path(tmp)
        change = root / "openspec" / "changes" / "demo"
        (change / ".flow").mkdir(parents=True)
        (change / ".decisions" / "decisions").mkdir(parents=True)
        (change / ".flow" / "requirements.json").write_text('{"version": 1}\n')
        (change / ".decisions" / "decisions" / "dec-1.json").write_text('{"decision_id": "dec-1"}\n')
        (root / ".openspec").mkdir()
        (root / ".openspec" / "project-profile.json").write_text('{"status": "OK"}\n')
        return root

    def test_snapshot_and_restore_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            RR.snapshot(root, force=True)
            (root / "openspec" / "changes" / "demo" / ".flow" / "requirements.json").unlink()
            (root / ".openspec" / "project-profile.json").unlink()
            out = RR.restore(root, force=True)
            self.assertEqual(out["restored"], 3)
            self.assertEqual(
                json.loads((root / "openspec/changes/demo/.flow/requirements.json").read_text()),
                {"version": 1})

    def test_tampered_bundle_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            RR.snapshot(root, force=True)
            (root / RR.BUNDLE / "files" / RR._bundle_rel(Path("openspec/changes/demo/.flow/requirements.json"))).write_text("tampered")
            (root / "openspec/changes/demo/.flow/requirements.json").unlink()
            with self.assertRaises(SystemExit):
                RR.restore(root)

    def test_restore_does_not_overwrite_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            RR.snapshot(root, force=True)
            with self.assertRaises(SystemExit):
                RR.restore(root)


if __name__ == "__main__":
    unittest.main()
