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


class SignedGateTest(unittest.TestCase):
    KEY = b"gate-test-key-0123456789abcdef"

    def _change(self, tmp: Path):
        from wf import requirements as R
        from wf.decision.model import DecisionOption, DecisionRequest
        from wf.decision.store import DecisionStore

        change = tmp / "c"
        change.mkdir()
        (change / ".openspec.yaml").write_text(
            "name: c\nstatus: aligned\nrequirement_hardening: true\n", encoding="utf-8")
        data = R.empty(change)
        R.add_requirement(data, statement="deliver X", source="user_input", kind="goal")
        R.set_project_context(data, {"fingerprint": "fp-1"})
        review = R.add_review(data, role="testing-acceptance-adversary", independent=True)
        R.import_findings(data, [
            {"id": "F1", "text": "missing edge case", "role": "testing-acceptance-adversary",
             "independent": True, "review_id": review["id"], "blocking": False}])
        baseline = R.build_baseline(data, decision_id="dec-gate", confirmed_by="user",
                                    hmac_key=self.KEY, require_independent_review=True)
        R.save(change, data)

        store = DecisionStore(change / ".decisions")
        record = DecisionRequest(
            decision_id="dec-gate", run_id="run-1", change_id="c", phase="0",
            task_id="", expert_role="product-manager",
            decision_type="requirement_scope", decision_level="L3",
            title="scope", question="approve?", input_hash=baseline["hash"],
            gate_hash="gate-1", status="APPROVED",
            why_human="scope is the acceptance root",
            options=[DecisionOption(option_id="accept", label="Accept",
                                    is_recommended=True)],
            responses=[{"action": "accept", "trust": "host-native",
                        "identity_verified": False, "responder": "user"}])
        store.save(record, event="decision-answered")
        return change

    def test_signed_baseline_passes_gate(self):
        import os
        tmp = Path(tempfile.mkdtemp())
        try:
            change = self._change(tmp)
            os.environ["OPENSPEC_REQUIREMENT_HMAC_KEY"] = self.KEY.decode()
            try:
                res = FG.build_res("probe")
                FG._requirement_gate(str(change), "1", res)
            finally:
                os.environ.pop("OPENSPEC_REQUIREMENT_HMAC_KEY", None)
            self.assertEqual(res.status, "PASS", "\n".join(res.lines))
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)

    def test_missing_key_blocks_gate(self):
        import os
        tmp = Path(tempfile.mkdtemp())
        try:
            change = self._change(tmp)
            os.environ.pop("OPENSPEC_REQUIREMENT_HMAC_KEY", None)
            os.environ.pop("OPENSPEC_REQUIREMENT_HMAC_KEY_FILE", None)
            os.environ.pop("OPENSPEC_DECISION_HMAC_KEY_FILE", None)
            res = FG.build_res("probe")
            FG._requirement_gate(str(change), "1", res)
            self.assertNotEqual(res.status, "PASS")
            self.assertIn("no external key", "\n".join(res.lines))
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


    def test_old_signed_baseline_rollback_blocks(self):
        import copy
        import os
        tmp = Path(tempfile.mkdtemp())
        try:
            from wf import requirements as R
            from wf.decision.model import DecisionOption, DecisionRequest
            from wf.decision.store import DecisionStore

            change = self._change(tmp)
            v1 = copy.deepcopy(R.load(change))
            data = R.load(change)
            R.add_requirement(data, statement="new scope", source="user_input",
                              rid="REQ-2")
            v2 = R.build_baseline(data, decision_id="dec-gate-2", confirmed_by="user",
                                  hmac_key=self.KEY, require_independent_review=True)
            R.save(change, data)
            store = DecisionStore(change / ".decisions")
            store.save(DecisionRequest(
                decision_id="dec-gate-2", run_id="run-2", change_id="c", phase="0",
                task_id="", expert_role="product-manager",
                decision_type="requirement_scope", decision_level="L3",
                title="scope v2", question="approve v2?",
                input_hash=v2["hash"], gate_hash="gate-2", status="APPROVED",
                why_human="scope is the acceptance root",
                options=[DecisionOption(option_id="accept", label="Accept",
                                        is_recommended=True)],
                responses=[{"action": "accept", "trust": "host-native",
                            "identity_verified": False, "responder": "user"}]),
                event="decision-answered")
            # Roll the requirements store back to v1 while the decision log keeps v2.
            R.save(change, v1)
            os.environ["OPENSPEC_REQUIREMENT_HMAC_KEY"] = self.KEY.decode()
            try:
                res = FG.build_res("probe")
                FG._requirement_gate(str(change), "1", res)
            finally:
                os.environ.pop("OPENSPEC_REQUIREMENT_HMAC_KEY", None)
            self.assertNotEqual(res.status, "PASS")
            self.assertIn("疑似回滚", "\n".join(res.lines))
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
