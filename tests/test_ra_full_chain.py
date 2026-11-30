"""RA15: the full interview -> signed baseline -> design -> dev -> test chain runs."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "e2e" / "ra_full_chain.py"


class FullChainTest(unittest.TestCase):
    def test_chain_passes_with_new_evidence(self):
        workdir = Path(tempfile.mkdtemp()) / "ra15"
        try:
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--workdir", str(workdir), "--json"],
                capture_output=True, text=True, timeout=300)
            self.assertEqual(proc.returncode, 0, proc.stderr[-3000:])
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "PASS")
            self.assertEqual(payload["gate"], "PASS")
            self.assertTrue(payload["tamper_caught"])
            run = json.loads((workdir / "ra15-run.json").read_text(encoding="utf-8"))
            self.assertEqual(run["decision"]["status"], "APPROVED")
            self.assertGreaterEqual(run["findings"]["total"], 4)
            self.assertEqual(run["findings"]["blocking_open"], 0)
            steps = {s["step"]: s for s in run["steps"]}
            self.assertEqual(steps["target tests (red)"]["exit"], 1)
            self.assertEqual(steps["target tests (green)"]["exit"], 0)
            baselines = [s for s in run["steps"]
                         if s["step"].startswith("req_ctl baseline")]
            self.assertIn(1, [s["exit"] for s in baselines])
            self.assertIn(0, [s["exit"] for s in baselines])
            self.assertNotEqual(run["knowledge"]["fingerprint_before"],
                                run["knowledge"]["fingerprint_after"])
        finally:
            shutil.rmtree(workdir.parent, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
