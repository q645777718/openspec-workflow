"""Phase 1 requirement gate: no confirmed baseline means no design."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import flow_gate as FG  # noqa: E402


class GateTest(unittest.TestCase):
    def test_missing_baseline_blocks(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            change = tmp / "c"
            change.mkdir()
            (change / ".openspec.yaml").write_text(
                "name: c\nstatus: aligned\nrequirement_hardening: true\n", encoding="utf-8")
            res = FG.build_res("probe")
            FG._requirement_gate(str(change), "1", res)
            self.assertNotEqual(res.status, "PASS")
            self.assertIn("requirement-hardening", "\n".join(res.lines))
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
