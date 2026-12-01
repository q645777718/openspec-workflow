"""Gate verified binding: pass rows must cite a checker/decision, not self-assert."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "scripts"))
import verify as V  # noqa: E402

G2_HASH = "123456789abc"


def make_change(tmp: str, required: bool = True, verified_by: str = "qc-report.md",
                hash_value: str = G2_HASH) -> Path:
    change = Path(tmp) / "openspec" / "changes" / "demo"
    change.mkdir(parents=True)
    yaml = "name: demo\nstatus: aligned\n"
    if required:
        yaml += "gate_binding: required\n"
    (change / ".openspec.yaml").write_text(yaml, encoding="utf-8")
    (change / "workpad.md").write_text(
        "| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |\n"
        "|---|---|---|---|---|---|---|---|\n"
        f"| G2 | specs | {hash_value} | pass | — | 1 | 2026-12-01T00:00+0800 | true |\n",
        encoding="utf-8")
    report = change / "qc-report.md"
    report.write_text(f"verified: true\n{hash_value}\n", encoding="utf-8")
    evidence_sha = hashlib.sha256(report.read_bytes()).hexdigest()
    (change / "gate-bindings.json").write_text(json.dumps({
        "G2": {"baseline_hash": hash_value, "verified_by": verified_by,
               "evidence": "qc-report.md", "evidence_sha256": evidence_sha,
               "verdict": "pass"}}, ensure_ascii=False), encoding="utf-8")
    return change


def status_of(root: Path) -> str:
    report = V.Report()
    V.check_gate_binding(str(root), {}, report)
    row = [s for c, s, _ in report.rows if c == "gate-binding"]
    return row[0] if row else "MISSING"


class GateBindingTests(unittest.TestCase):
    def test_required_change_with_checker_binding_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_change(tmp)
            self.assertEqual(status_of(Path(tmp)), V.PASS)

    def test_self_verified_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_change(tmp, verified_by="main-agent")
            self.assertEqual(status_of(Path(tmp)), V.FAIL)

    def test_hash_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            path = change / "gate-bindings.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["G2"]["baseline_hash"] = "different0hash"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(status_of(Path(tmp)), V.FAIL)

    def test_missing_evidence_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            (change / "qc-report.md").unlink()
            self.assertEqual(status_of(Path(tmp)), V.FAIL)

    def test_old_change_without_requirement_is_not_retroactive(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp, required=False)
            (change / "gate-bindings.json").unlink()
            self.assertEqual(status_of(Path(tmp)), V.SKIP)

    def test_archived_release_requires_real_decision(self):
        import flow_gate as FG
        with tempfile.TemporaryDirectory() as tmp:
            change = Path(tmp) / "openspec" / "changes" / "demo"
            change.mkdir(parents=True)
            (change / ".openspec.yaml").write_text(
                "name: demo\nstatus: archived\ndecision_gate: true\n", encoding="utf-8")
            (change / ".decisions").mkdir()
            res = FG.build_res("archived")
            FG._release_approval(str(change), "90bec28589a1", res)
            self.assertNotEqual(res.status, "PASS")

    def test_g5_without_release_decision_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = Path(tmp) / "openspec" / "changes" / "demo"
            change.mkdir(parents=True)
            (change / ".openspec.yaml").write_text(
                "name: demo\nstatus: archived\ngate_binding: required\n", encoding="utf-8")
            (change / "workpad.md").write_text(
                "| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |\n"
                "|---|---|---|---|---|---|---|---|\n"
                "| G5 | archive | 90bec28589a1 | pass | — | 1 | 2026-12-01T00:00+0800 | true |\n",
                encoding="utf-8")
            (change / "archive-report.md").write_text("archive\n", encoding="utf-8")
            sha = hashlib.sha256((change / "archive-report.md").read_bytes()).hexdigest()
            (change / "gate-bindings.json").write_text(json.dumps({
                "G5": {"baseline_hash": "90bec28589a1",
                       "verified_by": "decision:dec-missing",
                       "evidence": "archive-report.md", "evidence_sha256": sha,
                       "verdict": "pass"}}), encoding="utf-8")
            self.assertEqual(status_of(Path(tmp)), V.FAIL)


if __name__ == "__main__":
    unittest.main()
