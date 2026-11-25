"""End-to-end demo: a light and a high-risk change run through the real validators."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEMO = os.path.join(ROOT, "scripts", "intent_loop_demo.py")


class IntentLoopDemoTest(unittest.TestCase):
    def test_light_and_high_risk_changes_pass_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "evidence")
            proc = subprocess.run([sys.executable, DEMO, "--out", out],
                                  capture_output=True, text=True, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            readme = os.path.join(out, "README.md")
            self.assertTrue(os.path.isfile(readme))
            with open(readme, encoding="utf-8") as fh:
                text = fh.read()
            for label in ("intent-light/intake", "intent-light/trace",
                          "intent-light/clarify", "intent-light/flow-gate-start",
                          "intent-high/intake", "intent-high/trace",
                          "intent-high/fault-derivation",
                          "intent-high/flow-gate-start"):
                self.assertIn(label, text)
            for log in os.listdir(out):
                if log.endswith(".log"):
                    with open(os.path.join(out, log), encoding="utf-8") as fh:
                        self.assertIn("exit=0", fh.read(), log)


if __name__ == "__main__":
    unittest.main()
