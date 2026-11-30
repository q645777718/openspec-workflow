#!/usr/bin/env python3
"""Real-model Phase-3 E2E on the repository's Java order-service business sample.

Worker runs in an isolated Docker container; the declared Maven test runs on the
host (test isolation is reported separately and honestly, because the sample's
Maven dependencies are not baked into a test image). The target is a temporary
git copy; the base tree is never modified by the controller.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import workflow_ctl as CTL  # noqa: E402
import verify as V  # noqa: E402
from wf import audit as AUDIT  # noqa: E402
from wf import provider as PROVIDER  # noqa: E402

SAMPLE = ROOT / "examples" / "java-order-service"
STUB = """package com.example.orders.export;

/** One CSV row for the order export feed. */
public final class OrderExportRow {
    private OrderExportRow() {
    }

    public static String format(long id, long amountCents) {
        return id + "," + amountCents;
    }
}
"""
TEST = """package com.example.orders.export;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class OrderExportRowTest {
    @Test
    void includesCurrency() {
        assertEquals("1,2,CNY", OrderExportRow.format(1, 2));
    }
}
"""


def git(repo: Path, *args: str):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


def build_repo(base: Path) -> Path:
    target = base / "java-order-service"
    shutil.copytree(SAMPLE, target,
                    ignore=shutil.ignore_patterns("target", ".git", "*.class"))
    export_dir = target / "src/main/java/com/example/orders/export"
    export_dir.mkdir(parents=True, exist_ok=True)
    (export_dir / "OrderExportRow.java").write_text(STUB)
    test_dir = target / "src/test/java/com/example/orders/export"
    test_dir.mkdir(parents=True, exist_ok=True)
    (test_dir / "OrderExportRowTest.java").write_text(TEST)
    git(target, "init")
    git(target, "config", "user.name", "java-e2e")
    git(target, "config", "user.email", "java@local.invalid")
    git(target, "add", "-A")
    git(target, "commit", "-m", "base: export row without currency")
    return target


def build_change(target: Path) -> Path:
    change = target / "openspec" / "changes" / "java-export-currency"
    shutil.copytree(ROOT / "docs/testing/evidence/risk-profile-demo", change)
    task = {
        "task_id": "T01", "title": "include CNY in the order export row",
        "goal": "OrderExportRow.format appends the currency code CNY",
        "scope": "the export row formatter only",
        "inputs": [{"artifact": "execution-contract.md", "version": "revision:abcdef123456"}],
        "outputs": ["src/main/java/com/example/orders/export/OrderExportRow.java"],
        "read_set": ["src/test/java/com/example/orders/export/OrderExportRowTest.java"],
        "acceptance": ["OrderExportRow.format(1,2) == '1,2,CNY'"],
        "owner": "engineering-backend-architect", "depends_on": [],
        "write_set": ["src/main/java/com/example/orders/export/OrderExportRow.java"],
        "test_command": "mvn -B -q -Dtest=OrderExportRowTest test && grep -h 'Tests run:' target/surefire-reports/*.txt",
        "expected_evidence": ["evidence/T01.md"], "collaboration": "serial",
        "status": "pending",
        "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "created"}],
    }
    graph = {"version": 1, "change": change.name, "authority": "workpad",
             "collaboration": {"mode": "serial", "rationale": "single formatter",
                               "platform_supports_parallel": False},
             "tasks": [task]}
    (change / "task-graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n")
    workpad = change / "workpad.md"
    lines = workpad.read_text().splitlines()
    paths = V.load_gate_paths(str(ROOT))
    for i, line in enumerate(lines):
        if line.startswith(("| G0 ", "| G2 ")):
            cells = line.split("|")
            gid = cells[1].strip()
            rels = V.gate_files(paths, gid, change.name, str(target))
            cells[3] = " " + V.aggregate(rels, str(target)) + " "
            lines[i] = "|".join(cells)
    workpad.write_text("\n".join(lines) + "\n")
    return change


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--provider")
    ap.add_argument("--model")
    ap.add_argument("--provider-config")
    ap.add_argument("--from-zcode")
    ap.add_argument("--base-url")
    ap.add_argument("--sandbox", choices=["auto", "on", "off", "docker"], default="docker")
    ap.add_argument("--test-sandbox", choices=["auto", "on", "off", "docker"], default="off")
    ap.add_argument("--tokens", type=int, default=250000)
    ap.add_argument("--tool-calls", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--test-timeout", type=int, default=1800)
    ap.add_argument("--evidence-dir")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    provider = PROVIDER.resolve(provider_config=args.provider_config, from_zcode=args.from_zcode,
                                provider=args.provider, model=args.model, base_url=args.base_url)
    evidence_dir = Path(args.evidence_dir).resolve() if args.evidence_dir else None
    tmp = None if evidence_dir else tempfile.TemporaryDirectory()
    base = evidence_dir if evidence_dir else Path(tmp.name).resolve()
    started = time.time()
    try:
        for stale in ("business", "run"):
            shutil.rmtree(base / stale, ignore_errors=True)
        target = build_repo(base / "business")
        change = build_change(target)
        run_dir = base / "run"
        ns = argparse.Namespace(
            target=str(target), change_dir=str(change), phase="3", run_dir=str(run_dir),
            sandbox=args.sandbox, test_sandbox=args.test_sandbox, test_image=None,
            codegraph=False, max_tasks=1, max_attempts=1,
            timeout=args.timeout, test_timeout=args.test_timeout, test_network=False,
            tokens=args.tokens, tool_calls=args.tool_calls, budget_tokens=0, budget_cost=0.0,
            provider=provider.provider, model=provider.model,
            provider_config=None, from_zcode=None, base_url=provider.base_url,
            resolved_provider=provider, role_map=None, json=False,
        )
        try:
            CTL.run_phase3(ns, target, change, run_dir)
            status, error = "PASS", ""
        except Exception as exc:  # noqa: BLE001
            status, error = "FAIL", f"{type(exc).__name__}: {exc}"

        graph = json.loads((change / "task-graph.json").read_text(encoding="utf-8"))
        task_status = graph["tasks"][0]["status"]
        candidates = list((run_dir / "candidates").glob("T01-*.json")) if run_dir.exists() else []
        candidate = json.loads(candidates[0].read_text(encoding="utf-8")) if candidates else {}
        worker_isolation = (candidate.get("runtime") or {}).get("sandbox", {})
        test_isolation = None
        evidence_path = run_dir / "evidence.json"
        if evidence_path.exists():
            for entry in json.loads(evidence_path.read_text(encoding="utf-8")):
                if entry.get("kind") == "test":
                    test_isolation = entry.get("link", {}).get("isolation")
        branch = f"openspec/{change.name}/T01"
        shown = subprocess.run(["git", "-C", str(target), "show",
                                f"{branch}:src/main/java/com/example/orders/export/OrderExportRow.java"],
                               capture_output=True, text=True)
        base_untouched = (target / "src/main/java/com/example/orders/export/OrderExportRow.java"
                          ).read_text() == STUB
        audit_ok = (run_dir / "audit.jsonl").exists() and AUDIT.AuditLog(run_dir / "audit.jsonl").verify()[0]
        evidence_ok = (run_dir / "evidence.json").exists() and AUDIT.EvidenceIndex(run_dir / "evidence.json").verify()[0]
        report = {
            "status": status, "error": error, "task_status": task_status,
            "provider": provider.safe(), "worker_isolation": worker_isolation,
            "test_isolation_enforced": test_isolation,
            "usage": candidate.get("usage", {}),
            "base_tree_untouched": base_untouched,
            "worktree_has_edit": "CNY" in shown.stdout,
            "audit_verified": audit_ok, "evidence_verified": evidence_ok,
            "duration_s": round(time.time() - started, 2),
            "run_dir": str(run_dir),
        }
        report["ok"] = (status == "PASS" and task_status == "review" and base_untouched
                        and report["worktree_has_edit"] and audit_ok and evidence_ok)
        if evidence_dir:
            (evidence_dir / "summary.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(f"JAVA E2E {'PASS' if report['ok'] else 'FAIL'} task={task_status}")
            for key in ("worker_isolation", "test_isolation_enforced", "usage",
                        "base_tree_untouched", "worktree_has_edit", "audit_verified",
                        "evidence_verified", "duration_s"):
                print(f"  {key}: {report[key]}")
            if error:
                print(f"  error: {error}")
        return 0 if report["ok"] else 1
    finally:
        if tmp is not None:
            tmp.cleanup()


if __name__ == "__main__":
    sys.exit(main())
