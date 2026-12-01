"""Sandbox capability honesty: a present backend binary is not enforcement."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import sandbox as SB  # noqa: E402


def _probe(system, which):
    def fake_which(name):
        return which.get(name)
    with mock.patch.object(SB.platform, "system", return_value=system), \
            mock.patch.object(SB.shutil, "which", side_effect=fake_which):
        return SB.probe()


class ProbeHonestyTests(unittest.TestCase):
    def test_bwrap_is_available_but_not_enforced(self):
        info = _probe("Linux", {"bwrap": "/usr/bin/bwrap"})
        self.assertTrue(info["available"])
        self.assertFalse(info["implemented"])
        self.assertFalse(info["enforced"])
        self.assertEqual(info["mechanism"], "bwrap")
        self.assertIn("not implemented", info["note"])

    def test_sandbox_exec_is_enforced_when_available(self):
        info = _probe("Darwin", {"sandbox-exec": "/usr/bin/sandbox-exec"})
        self.assertTrue(info["available"])
        self.assertTrue(info["implemented"])
        self.assertTrue(info["enforced"])
        self.assertEqual(info["mechanism"], "sandbox-exec")
        self.assertEqual(info["note"], "")

    def test_no_backend_is_not_enforced(self):
        info = _probe("Linux", {})
        self.assertFalse(info["available"])
        self.assertFalse(info["implemented"])
        self.assertFalse(info["enforced"])
        self.assertEqual(info["mechanism"], "none")

    def test_sandbox_context_reports_unimplemented_backend_as_not_enforced(self):
        def fake_which(name):
            return "/usr/bin/bwrap" if name == "bwrap" else None
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(SB.platform, "system", return_value="Linux"), \
                mock.patch.object(SB.shutil, "which", side_effect=fake_which):
            spec = SB.SandboxSpec(allow_network=False,
                                  write_roots=(Path(tmp),), backend="bwrap")
            box = SB.Sandbox(spec, Path(tmp))
        self.assertFalse(box.enforced)
        self.assertIn("not implemented", box.info["note"])


if __name__ == "__main__":
    unittest.main()
