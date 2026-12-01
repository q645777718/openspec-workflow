#!/usr/bin/env python3
"""Independent adversarial probe (run outside the repo).

Covers: forged NEW query evidence, self-declared legacy, and a same-name
declaration masquerading as reuse. Exits 0 only if every attack is rejected.
"""
import json, shutil, sys, tempfile
from pathlib import Path

REPO = Path("/Users/amireux/Documents/project/openspec-workflow")
sys.path.insert(0, str(REPO / "scripts"))
from wf import capabilities as CAP  # noqa: E402
from wf import code_assets as CA  # noqa: E402

results = []

def check(name, rejected, detail):
    results.append((name, bool(rejected), detail))
    print(f"[{'REJECTED' if rejected else 'ACCEPTED!'}] {name}: {detail}")

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

tmp = Path(tempfile.mkdtemp(prefix="acceptance-probe-"))
try:
    # A. Forged query evidence with full trust/tool/executed fields but no store.
    target = tmp / "target"; write(target / "src" / "A.java", "class A {}")
    forged = []
    for i, (qid, qt) in enumerate((("q-" + "a" * 16, "content-scan"),
                                   ("q-" + "b" * 16, "path-scan"))):
        forged.append({
            "evidence_version": 1, "query_id": qid, "target": str(target.resolve()),
            "workspace": str(tmp), "fingerprint": "0" * 16,
            "fingerprint_root": str(REPO), "query_type": qt, "strategy": qt,
            "query": "formatter", "tool": "content-scan",
            "executed_at": "2026-01-01T00:00:00Z",
            "result_summary": {"hits": []}, "result_sha256": "0" * 64, "hits": [],
            "owner": "arch", "requirement": "r", "change": None, "task": None,
            "source": "code_assets.record_search", "trust": "tool", "executed": True,
            "signature": {"alg": "hmac-sha256", "key_id": "0" * 16, "value": "0" * 64},
        })
    analysis = {"decision": "NEW", "reason": "no candidate",
                "target": str(target.resolve()), "fingerprint": "0" * 16,
                "searches": forged}
    out = CA.verify_applied(analysis, "class X {}")
    check("forged_query_evidence", not out.get("ok"), out.get("reason", ""))

    # B. Self-declared legacy without a signed registry entry.
    repo = tmp / "repo"
    write(repo / "docs" / "adr" / "0001-old.md", "old")
    body = ("name: c1\nstatus: aligned\ncapability_profile: legacy\n"
            "legacy_source: docs/adr/0001-old.md\nlegacy_reason: pre-policy\n"
            "requirement_hardening: false\ncodebase_aware: false\n"
            "decision_gate: false\naudit_evidence: false\n")
    change = repo / "openspec" / "changes" / "c1"
    write(change / ".openspec.yaml", body)
    resolved = CAP.resolve(change)
    enabled = {cap: bool(resolved.get(cap, {}).get("enabled")) for cap in CAP.MANDATORY}
    check("self_declared_legacy", all(enabled.values()), json.dumps(enabled, sort_keys=True))

    # C. Same-name method declaration masquerading as reuse.
    decl = CA.verify_applied(
        {"decision": "REUSE", "candidates": [{"symbol": "CurrencyFormatter",
                                              "file": "CurrencyFormatter.java"}]},
        "void CurrencyFormatter(String x) { return; }")
    kinds = [d.get("kind") for item in decl.get("declarations", [])
             for d in item.get("declarations", [])]
    check("same_name_declaration", not decl.get("ok"),
          f"ok={decl.get('ok')} declarations={kinds}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

failed = [r for r in results if not r[1]]
print(json.dumps({"attacks": len(results), "rejected": len(results) - len(failed),
                  "accepted": len(failed)}, ensure_ascii=False))
sys.exit(0 if not failed else 1)
