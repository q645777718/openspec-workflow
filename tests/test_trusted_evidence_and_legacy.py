"""Paired positive/negative tests for the 2026-11-30 defect repair.

Defect 1 (FH05/F2): NEW search evidence could be forged as full JSON fields.
Defect 2 (FH03/F4): a change could self-declare legacy and disable mandatory
capabilities.
Defect 3 (FH04/F3): a same-name method declaration counted as reuse.

Every negative is paired with a positive that must still pass, so a fix cannot
"pass" by rejecting everything.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import flow_gate as FG  # noqa: E402
import verify as V  # noqa: E402
from wf import capabilities as CAP  # noqa: E402
from wf import code_assets as CA  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Defect 1: trusted search evidence
# ---------------------------------------------------------------------------
class TrustedSearchEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.target = self.tmp / "target"
        write(self.target / "src" / "A.java", "class A {}")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # -- helpers ----------------------------------------------------------
    def _record(self, query_type="content-scan", query="formatter", tool="content-scan",
                hits=None, change=None, task=None):
        return CA.record_search(self.target, ROOT, query_type=query_type, query=query,
                                tool=tool, owner="arch", requirement="r", hits=hits,
                                change=change, task=task)

    def _pair(self, **kwargs):
        return [self._record(**kwargs),
                self._record(query_type="path-scan", query="formatter",
                             tool="path-scan", **kwargs)]

    def _analysis(self, records, *, target=None, **extra):
        payload = {"decision": "NEW", "reason": "no candidate",
                   "target": str((target or self.target).resolve()),
                   "fingerprint": records[0]["fingerprint"], "searches": records}
        payload.update(extra)
        return payload

    def _forged(self, **over):
        record = {
            "evidence_version": 1, "query_id": "q-" + "0" * 16,
            "target": str(self.target.resolve()), "workspace": str(self.tmp),
            "fingerprint": "0" * 16, "fingerprint_root": str(ROOT),
            "query_type": "content-scan", "strategy": "content-scan", "query": "x",
            "tool": "t", "executed_at": "2026-01-01T00:00:00Z",
            "result_summary": {"hits": []}, "result_sha256": "0" * 64, "hits": [],
            "owner": "arch", "requirement": "r", "change": None, "task": None,
            "source": "code_assets.record_search", "trust": "tool", "executed": True,
            "signature": {"alg": "hmac-sha256", "key_id": "0" * 16, "value": "0" * 64},
        }
        record.update(over)
        return record

    def assert_rejected(self, analysis):
        result = CA.verify_applied(analysis, "class X {}")
        self.assertFalse(result["ok"], result)
        self.assertTrue(result.get("reason"), result)
        return result

    # -- positives --------------------------------------------------------
    def test_real_two_strategies_pass(self):
        analysis = self._analysis(self._pair())
        result = CA.verify_applied(analysis, "class X {}")
        self.assertTrue(result["ok"], result)
        self.assertEqual(len(result["queries"]), 2)

    def test_real_zero_candidates_pass(self):
        analysis = self._analysis(self._pair(hits=[]))
        self.assertTrue(CA.verify_applied(analysis, "class X {}")["ok"])

    def test_real_changed_scope_distinct_strategies_pass(self):
        analysis = self._analysis(self._pair(change="c1"), change="c1")
        self.assertTrue(CA.verify_applied(analysis, "class X {}")["ok"])

    def test_result_hash_recomputes(self):
        records = self._pair()
        for record in records:
            digest = hashlib.sha256(
                json.dumps(record["result_summary"], ensure_ascii=False, sort_keys=True,
                           separators=(",", ":")).encode("utf-8")).hexdigest()
            self.assertEqual(record["result_sha256"], digest)
        self.assertTrue(CA.verify_applied(self._analysis(records), "class X {}")["ok"])

    def test_analyze_real_entry_binds_store(self):
        out = CA.analyze("区块链发票核销", self.target, ROOT)
        self.assertEqual(out["decision"], "NEW")
        self.assertTrue(CA.verify_applied(out, "class X {}")["ok"], out.get("searches"))
        stored = CA.lookup_search(self.target, out["searches"][0]["query_id"])
        self.assertIsNotNone(stored)
        self.assertIn("signature", stored)

    # -- negatives --------------------------------------------------------
    def test_full_forged_trust_tool_is_rejected(self):
        self._record()  # real store exists; forged ids are simply absent
        forged = [self._forged(query_id="q-" + "a" * 16, source="forged"),
                  self._forged(query_id="q-" + "b" * 16, query_type="path-scan",
                               query="y", source="forged")]
        result = self.assert_rejected(self._analysis(forged))
        self.assertIn("not found in trusted evidence store", result["reason"])

    def test_full_fields_source_string_without_store_is_rejected(self):
        self._record()  # the literal source string is not authentication
        forged = [self._forged(query_id="q-" + "c" * 16),
                  self._forged(query_id="q-" + "d" * 16, query_type="path-scan", query="y")]
        result = self.assert_rejected(self._analysis(forged))
        self.assertIn("not found in trusted evidence store", result["reason"])

    def test_random_query_id_is_rejected(self):
        records = self._pair()
        for record in records:
            record["query_id"] = "q-" + "e" * 16
        self.assert_rejected(self._analysis(records))

    def test_modified_result_sha_is_rejected(self):
        records = self._pair()
        records[0]["result_sha256"] = "f" * 64
        self.assert_rejected(self._analysis(records))

    def test_modified_result_with_old_hash_is_rejected(self):
        records = self._pair()
        records[0]["result_summary"] = {"hits": ["evil"]}
        records[0]["hits"] = ["evil"]
        self.assert_rejected(self._analysis(records))

    def test_project_a_record_for_project_b_is_rejected(self):
        records = self._pair()
        other = self.tmp / "target-b"
        write(other / "src" / "B.java", "class B {}")
        self.assert_rejected(self._analysis(records, target=other))

    def test_stale_fingerprint_is_rejected(self):
        records = self._pair()
        analysis = self._analysis(records)
        write(self.target / "src" / "B.java", "class " + "B" * 200 + " {}")
        result = self.assert_rejected(analysis)
        self.assertIn("fingerprint is stale", result["reason"])

    def test_other_change_binding_is_rejected(self):
        records = [self._record(change="other", task="T9"),
                   self._record(query_type="path-scan", query="formatter",
                                tool="path-scan", change="other", task="T9")]
        result = self.assert_rejected(self._analysis(records, change="mine", task="T1"))
        self.assertIn("another", result["reason"])

    def test_duplicate_same_query_is_rejected(self):
        first = self._record()
        second = self._record()
        self.assertNotEqual(first["query_id"], second["query_id"])
        result = self.assert_rejected(self._analysis([first, second]))
        self.assertIn("two distinct query strategies", result["reason"])

    def test_missing_store_is_rejected(self):
        analysis = self._analysis(self._pair())
        (self.target / ".flow" / "code-assets" / "search-evidence.jsonl").unlink()
        result = self.assert_rejected(analysis)
        self.assertIn("store is missing", result["reason"])

    def test_corrupt_store_is_rejected(self):
        analysis = self._analysis(self._pair())
        write(self.target / ".flow" / "code-assets" / "search-evidence.jsonl", "not json\n")
        result = self.assert_rejected(analysis)
        self.assertIn("corrupt", result["reason"])

    def test_deleted_real_record_is_rejected(self):
        analysis = self._analysis(self._pair())
        store = self.target / ".flow" / "code-assets" / "search-evidence.jsonl"
        lines = [ln for ln in store.read_text(encoding="utf-8").splitlines() if ln.strip()]
        store.write_text("\n".join(lines[1:]) + "\n", encoding="utf-8")
        result = self.assert_rejected(analysis)
        self.assertIn("not found in trusted evidence store", result["reason"])

    def test_tampered_store_signature_is_rejected(self):
        analysis = self._analysis(self._pair())
        store = self.target / ".flow" / "code-assets" / "search-evidence.jsonl"
        records = [json.loads(ln) for ln in store.read_text(encoding="utf-8").splitlines() if ln]
        records[0]["hits"] = ["tampered"]
        records[0]["result_summary"] = {"hits": ["tampered"]}
        store.write_text("\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True)
                                   for r in records) + "\n", encoding="utf-8")
        result = self.assert_rejected(analysis)
        self.assertIn("signature mismatch", result["reason"])


    def test_non_object_store_signature_is_rejected_without_raising(self):
        analysis = self._analysis(self._pair())
        store = self.target / ".flow" / "code-assets" / "search-evidence.jsonl"
        records = [json.loads(ln) for ln in store.read_text(encoding="utf-8").splitlines() if ln]
        for bad in ("bad", None, 0):
            records[0]["signature"] = bad
            store.write_text("\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True)
                                       for r in records) + "\n", encoding="utf-8")
            result = CA.verify_applied(analysis, "class X {}")
            self.assertFalse(result["ok"], result)
            self.assertIn("signature", result["reason"])

    def test_read_only_key_creation_fails_closed(self):
        with patch.object(CA, "_load_evidence_key", side_effect=OSError("read-only")):
            record = self._record()
        self.assertTrue(str(record.get("store_error", "")).startswith("key:"), record)
        analysis = self._analysis([record, self._forged(query_id="q-" + "9" * 16,
                                                        query_type="path-scan", query="y")])
        result = CA.verify_applied(analysis, "class X {}")
        self.assertFalse(result["ok"], result)


# ---------------------------------------------------------------------------
# Defect 2: trusted legacy registry
# ---------------------------------------------------------------------------
class LegacyRegistryTests(unittest.TestCase):
    BODY = ("name: {name}\nstatus: aligned\ncapability_profile: legacy\n"
            "legacy_source: docs/adr/0001-old.md\nlegacy_reason: pre-policy\n"
            "requirement_hardening: false\ncodebase_aware: false\n"
            "decision_gate: false\naudit_evidence: false\n")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        (self.repo / "openspec" / "changes" / "archive" / "2026-01-01-old").mkdir(parents=True)
        write(self.repo / "docs" / "adr" / "0001-old.md", "old")
        write(self.repo / "docs" / "testing" / "evidence" / "e.md", "evidence")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def change(self, name="c1", body=None):
        path = self.repo / "openspec" / "changes" / name
        path.mkdir(parents=True, exist_ok=True)
        write(path / ".openspec.yaml", body if body is not None else self.BODY.format(name=name))
        return path

    def caps(self, change):
        return {cap: CAP.enabled(change, cap) for cap in CAP.MANDATORY}

    def assert_all_enabled(self, change):
        self.assertEqual(self.caps(change), {cap: True for cap in CAP.MANDATORY})

    def register(self, name="c1", caps=("requirement_hardening",), **over):
        yaml = self.repo / "openspec" / "changes" / name / ".openspec.yaml"
        if not yaml.exists():
            self.change(name)
        kwargs = {"change": name, "source": "docs/adr/0001-old.md", "caps": list(caps),
                  "reason": "pre-policy", "approved_by": "human:test"}
        kwargs.update(over)
        return CAP.register_legacy(self.repo, **kwargs)

    # -- negatives --------------------------------------------------------
    def test_self_declared_archive_source_rejected(self):
        change = self.change(body=self.BODY.format(name="c1").replace(
            "docs/adr/0001-old.md", "openspec/changes/archive/2026-01-01-old"))
        self.assert_all_enabled(change)

    def test_self_declared_adr_source_rejected(self):
        self.assert_all_enabled(self.change())

    def test_self_declared_test_evidence_rejected(self):
        change = self.change(body=self.BODY.format(name="c1").replace(
            "docs/adr/0001-old.md", "docs/testing/evidence/e.md"))
        self.assert_all_enabled(change)

    def test_copied_legacy_fields_for_other_change_rejected(self):
        self.register("c1")
        copied = self.change("c2")
        self.assert_all_enabled(copied)

    def test_registry_registered_change_id_mismatch_rejected(self):
        self.register("c1")
        copied = self.repo / "openspec" / "changes" / "c1-copy"
        shutil.copytree(self.repo / "openspec" / "changes" / "c1", copied)
        self.assert_all_enabled(copied)

    def test_forged_signature_rejected(self):
        self.register("c1")
        change = self.change("c1")
        path = self.repo / "openspec" / "legacy-registry.json"
        data = read_json(path)
        data["entries"][0]["signature"]["value"] = "0" * 64
        write(path, json.dumps(data))
        self.assert_all_enabled(change)

    def test_forged_approver_or_reason_rejected(self):
        self.register("c1")
        change = self.change("c1")
        path = self.repo / "openspec" / "legacy-registry.json"
        original = path.read_text(encoding="utf-8")
        for field in ("approved_by", "reason"):
            data = json.loads(original)
            data["entries"][0][field] = "forged"
            write(path, json.dumps(data))
            self.assert_all_enabled(change)
        write(path, original)

    def test_expired_registry_entry_rejected(self):
        self.register("c1", expires_at="2000-01-01T00:00:00Z")
        self.assert_all_enabled(self.change("c1"))

    def test_registry_missing_corrupt_malformed_rejected(self):
        change = self.change("c1")
        path = self.repo / "openspec" / "legacy-registry.json"
        self.assert_all_enabled(change)  # missing
        write(path, "{not json")
        self.assert_all_enabled(change)
        write(path, json.dumps({"version": 1, "entries": "nope"}))
        self.assert_all_enabled(change)

    def test_registry_without_key_rejected(self):
        entry = self.register("c1")
        self.assertFalse(CAP.enabled(self.change("c1"), "requirement_hardening"))
        (self.repo / ".flow" / "legacy" / "registry.key").unlink()
        self.assert_all_enabled(self.change("c1"))

    def test_copied_registry_to_other_workspace_rejected(self):
        self.register("c1")
        other = self.tmp / "other-repo"
        shutil.copytree(self.repo, other)
        self.assert_all_enabled(other / "openspec" / "changes" / "c1")

    def test_deleted_openspec_yaml_or_fields_enforced(self):
        self.register("c1")
        change = self.change("c1")
        (change / ".openspec.yaml").unlink()
        self.assert_all_enabled(change)
        write(change / ".openspec.yaml", "name: c1\ncapability_profile: legacy\n")
        self.assert_all_enabled(change)
        write(change / ".openspec.yaml",
              "name: c1\ncapability_profile: current-2026-11\n"
              "requirement_hardening: false\ncodebase_aware: false\n")
        self.assert_all_enabled(change)

    # -- positives --------------------------------------------------------
    def test_unreadable_registry_key_enforces_and_cli_stays_json(self):
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            self.skipTest("root can read a 000 key; permission denial is untestable")
        self.register("c1")
        change = self.change("c1")
        key_path = self.repo / ".flow" / "legacy" / "registry.key"
        os.chmod(key_path, 0)
        try:
            self.assert_all_enabled(change)
            result = CAP.verify_registry(self.repo)
            self.assertFalse(result["ok"], result)
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "legacy_ctl.py"),
                 "verify", "--repo", str(self.repo)],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertFalse(payload["ok"])
        finally:
            os.chmod(key_path, 0o600)

    def test_unreadable_env_key_file_enforces(self):
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            self.skipTest("root can read a 000 key; permission denial is untestable")
        self.register("c1")
        change = self.change("c1")
        bad = self.tmp / "bad.key"
        bad.write_bytes(b"x")
        os.chmod(bad, 0)
        try:
            with patch.dict(os.environ, {"OPENSPEC_LEGACY_HMAC_KEY_FILE": str(bad)}):
                self.assert_all_enabled(change)
                self.assertFalse(CAP.verify_registry(self.repo)["ok"])
        finally:
            os.chmod(bad, 0o600)

    def test_register_with_unreadable_key_returns_value_error(self):
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            self.skipTest("root can read a 000 key; permission denial is untestable")
        self.change("c1")
        key_path = self.repo / ".flow" / "legacy" / "registry.key"
        key_path.parent.mkdir(parents=True, exist_ok=True)
        key_path.write_bytes(b"x")
        os.chmod(key_path, 0)
        try:
            with self.assertRaises(ValueError):
                CAP.register_legacy(self.repo, change="c1", source="docs/adr/0001-old.md",
                                    caps=["requirement_hardening"], reason="old",
                                    approved_by="human:test")
        finally:
            os.chmod(key_path, 0o600)

    def test_non_object_signature_never_raises_and_enforces(self):
        self.register("c1")
        change = self.change("c1")
        path = self.repo / "openspec" / "legacy-registry.json"
        data = read_json(path)
        for bad in ("bad", None, 0):
            data["entries"][0]["signature"] = bad
            write(path, json.dumps(data))
            self.assert_all_enabled(change)
            result = CAP.verify_registry(self.repo)
            self.assertFalse(result["ok"], result)

    def test_decision_gate_semantics_follow_registered_scope(self):
        self.change("c1", body="name: c1\ncapability_profile: legacy\n"
                               "legacy_source: docs/adr/0001-old.md\n"
                               "legacy_reason: old\nrequirement_hardening: false\n")
        self.register("c1", caps=["requirement_hardening"])
        # decision_gate was not excepted, so it must still be enforced.
        self.assertTrue(CAP.is_current_profile(self.repo / "openspec" / "changes" / "c1"))
        self.change("c2", body="name: c2\ncapability_profile: legacy\n"
                               "legacy_source: docs/adr/0001-old.md\n"
                               "legacy_reason: old\ndecision_gate: false\n")
        self.register("c2", caps=["decision_gate"])
        self.assertFalse(CAP.is_current_profile(self.repo / "openspec" / "changes" / "c2"))

    def test_registered_legacy_narrow_scope_only(self):
        self.register("c1", caps=["requirement_hardening"])
        change = self.change("c1")
        self.assertEqual(self.caps(change), {
            "requirement_hardening": False, "codebase_aware": True,
            "decision_gate": True, "audit_evidence": True})
        self.assertFalse(FG._requirement_hardening(str(change)))
        self.assertTrue(FG._codebase_aware(str(change)))

    def test_registered_legacy_out_of_scope_stays_enabled(self):
        self.register("c1", caps=["codebase_aware"])
        change = self.change("c1")
        self.assertEqual(self.caps(change), {
            "requirement_hardening": True, "codebase_aware": False,
            "decision_gate": True, "audit_evidence": True})

    def test_registry_entry_keeps_audit_fields(self):
        entry = self.register("c1", caps=["audit_evidence"])
        for field in ("change", "source", "caps", "reason", "approved_by",
                      "repo_root", "registered_at", "signature"):
            self.assertIn(field, entry)
        self.assertTrue(CAP.verify_registry(self.repo)["ok"])

    def test_normal_current_change_unaffected(self):
        change = self.change("modern", body="name: modern\ncapability_profile: current-2026-11\n"
                                            "requirement_hardening: false\n")
        self.assert_all_enabled(change)


# ---------------------------------------------------------------------------
# Defect 3: reference evidence, not symbol text
# ---------------------------------------------------------------------------
class ReferenceEvidenceTests(unittest.TestCase):
    SYMBOL = "CurrencyFormatter"

    def result(self, text: str) -> dict:
        return CA.verify_applied(
            {"decision": "REUSE", "candidates": [{"symbol": self.SYMBOL,
                                                  "file": "CurrencyFormatter.java"}]}, text)

    def assert_kind(self, result: dict, kind: str):
        kinds = [k for ev in result.get("evidence", []) for k in ev.get("kinds", [])]
        self.assertIn(kind, kinds, result)

    def assert_declaration(self, result: dict, kind: str):
        kinds = [d.get("kind") for item in result.get("declarations", [])
                 for d in item.get("declarations", [])]
        self.assertIn(kind, kinds, result)

    # -- negatives --------------------------------------------------------
    def test_java_method_declaration_rejected(self):
        result = self.result("void CurrencyFormatter(String x) { return; }")
        self.assertFalse(result["ok"], result)
        self.assert_declaration(result, "method_declaration")

    def test_python_def_rejected(self):
        result = self.result("def CurrencyFormatter(x):\n    return x")
        self.assertFalse(result["ok"], result)
        self.assert_declaration(result, "function_declaration")

    def test_js_function_rejected(self):
        result = self.result("function CurrencyFormatter(x) { return x; }")
        self.assertFalse(result["ok"], result)
        self.assert_declaration(result, "function_declaration")

    def test_local_variable_rejected(self):
        result = self.result("class N { CurrencyFormatter x; }")
        self.assertFalse(result["ok"], result)
        self.assert_kind(result, "type_reference")

    def test_unused_import_rejected(self):
        result = self.result("import com.x.CurrencyFormatter;\nclass N {}")
        self.assertFalse(result["ok"], result)

    def test_comment_rejected(self):
        result = self.result("// CurrencyFormatter could be used later\nclass N {}")
        self.assertFalse(result["ok"], result)

    def test_string_rejected(self):
        result = self.result('String s = "CurrencyFormatter";')
        self.assertFalse(result["ok"], result)

    def test_test_name_and_message_rejected(self):
        result = self.result('String test_CurrencyFormatter_works = "CurrencyFormatter failed";')
        self.assertFalse(result["ok"], result)

    def test_unrelated_scope_declaration_rejected(self):
        result = self.result("class Other { void CurrencyFormatter() {} }")
        self.assertFalse(result["ok"], result)
        self.assert_declaration(result, "method_declaration")

    def test_declaration_plus_local_call_rejected(self):
        result = self.result("void CurrencyFormatter(){} void g(){ CurrencyFormatter(); }")
        self.assertFalse(result["ok"], result)
        self.assert_declaration(result, "method_declaration")

    def test_only_type_definition_rejected(self):
        result = self.result("class CurrencyFormatter {}")
        self.assertFalse(result["ok"], result)
        self.assert_declaration(result, "type_declaration")

    # -- positives --------------------------------------------------------
    def test_instance_method_call_through_parameter(self):
        result = self.result("class N { void g(CurrencyFormatter fmt){ fmt.format(1); } }")
        self.assertTrue(result["ok"], result)
        self.assert_kind(result, "composition")

    def test_real_constructor(self):
        result = self.result("class N { Object o = new CurrencyFormatter(); }")
        self.assertTrue(result["ok"], result)
        self.assert_kind(result, "constructor")

    def test_dependency_injection_and_use(self):
        result = self.result("class N { @Autowired CurrencyFormatter fmt; "
                             "void g(){ fmt.format(1); } }")
        self.assertTrue(result["ok"], result)
        self.assert_kind(result, "dependency_injection")

    def test_inheritance(self):
        result = self.result("class N extends CurrencyFormatter {}")
        self.assertTrue(result["ok"], result)
        self.assert_kind(result, "inheritance")

    def test_composition_and_delegation(self):
        result = self.result("class N { private CurrencyFormatter fmt = new CurrencyFormatter(); "
                             "void g(){ fmt.format(1); } }")
        self.assertTrue(result["ok"], result)
        self.assert_kind(result, "composition")

    def test_annotation_multiline_generic_use(self):
        result = self.result("@Inject\nprivate CurrencyFormatter[] fx = new CurrencyFormatter[1];\n"
                             "void g(){ fx[0].format(1); }")
        self.assertTrue(result["ok"], result)
        self.assert_kind(result, "constructor")
        self.assert_kind(result, "dependency_injection")

    def test_static_call(self):
        result = self.result("CurrencyFormatter.format(1);")
        self.assertTrue(result["ok"], result)
        self.assert_kind(result, "static_call")


# ---------------------------------------------------------------------------
# Entry points: the fixes must be reachable from real gates
# ---------------------------------------------------------------------------
class EntryPointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        (self.repo / "openspec" / "changes" / "legacy" / "evidence").mkdir(parents=True)
        (self.repo / "openspec" / "changes" / "modern" / "evidence").mkdir(parents=True)
        write(self.repo / "docs" / "adr" / "0001-old.md", "old")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_requirement_gate_rejects_self_declared_legacy(self):
        change = self.repo / "openspec" / "changes" / "legacy"
        write(change / ".openspec.yaml",
              "name: legacy\ncapability_profile: legacy\nlegacy_source: docs/adr/0001-old.md\n"
              "legacy_reason: old\nrequirement_hardening: false\n")
        self.assertTrue(FG._requirement_hardening(str(change)))

    def test_requirement_gate_honors_registered_legacy(self):
        change = self.repo / "openspec" / "changes" / "legacy"
        write(change / ".openspec.yaml",
              "name: legacy\ncapability_profile: legacy\nlegacy_source: docs/adr/0001-old.md\n"
              "legacy_reason: old\nrequirement_hardening: false\n")
        CAP.register_legacy(self.repo, change="legacy", source="docs/adr/0001-old.md",
                            caps=["requirement_hardening"], reason="old",
                            approved_by="human:test")
        self.assertFalse(FG._requirement_hardening(str(change)))

    def test_verify_reuse_first_rejects_forged_new(self):
        analysis = {"decision": "NEW", "reason": "none", "target": str(self.repo.resolve()),
                    "fingerprint": "0" * 16,
                    "searches": [{"executed": True, "strategy": "a", "hits": [],
                                  "query_id": "q-" + "0" * 16},
                                 {"executed": True, "strategy": "b", "hits": [],
                                  "query_id": "q-" + "1" * 16}]}
        write(self.repo / "openspec" / "changes" / "modern" / "evidence" / "reuse-analysis.json",
              json.dumps(analysis))
        report = V.Report()
        V.check_reuse_first(str(self.repo), {}, report)
        statuses = {check: status for check, status, _ in report.rows}
        self.assertEqual(statuses.get("reuse-first"), V.FAIL)

    def test_flow_gate_codebase_aware_rejects_forged_new(self):
        analysis = {"decision": "NEW", "reason": "none", "target": str(self.repo.resolve()),
                    "fingerprint": "0" * 16,
                    "searches": [{"executed": True, "strategy": "a", "hits": [],
                                  "query_id": "q-" + "0" * 16},
                                 {"executed": True, "strategy": "b", "hits": [],
                                  "query_id": "q-" + "1" * 16}]}
        change = self.repo / "openspec" / "changes" / "modern"
        write(change / ".openspec.yaml", "name: modern\ncapability_profile: current-2026-11\n")
        write(change / "evidence" / "reuse-analysis.json", json.dumps(analysis))
        res = FG.build_res("probe")
        FG._codebase_aware_gate(str(change), str(self.repo), "1", res)
        text = "\n".join(res.lines)
        self.assertIn("查询证据不可信", text)


if __name__ == "__main__":
    unittest.main()
