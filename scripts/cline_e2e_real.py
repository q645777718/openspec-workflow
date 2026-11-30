#!/usr/bin/env python3
"""Real end-to-end Phase-3 run on a throwaway business-like repository.

Builds a small "order export" service whose test fails until the model adds a
currency column, then drives the six-phase controller (real gates, real
`sandbox-exec` isolation, real pinned @cline/sdk, real model) and reports what
actually happened. The target repo is a temporary git repository; the base tree
is never modified by the controller (edits land on a worktree branch).

Usage:
    python3 scripts/cline_e2e_real.py --from-zcode deepseek
    python3 scripts/cline_e2e_real.py --provider anthropic --model <id> \
        --provider-config /path/provider.json      # apiKeyEnv-based, no secrets in file

Exit 0 only if the candidate was produced, applied on a worktree branch, the
declared test passed, and the controller stopped at "review" (never "done").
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

SOURCE = '''"""Order export formatting."""


def export_row(order):
    return f"{order['id']},{order['amount']}"
'''

TEST = '''import unittest

from src.order_export import export_row


class ExportRowTest(unittest.TestCase):
    def test_includes_currency(self):
        self.assertEqual(export_row({"id": 1, "amount": 2}), "1,2,CNY")


if __name__ == "__main__":
    unittest.main()
'''


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


def build_repo(base: Path) -> Path:
    target = base / "order-export"
    (target / "src").mkdir(parents=True)
    (target / "tests").mkdir(parents=True)
    (target / "__init__.py").write_text("")
    (target / "src" / "__init__.py").write_text("")
    (target / "tests" / "__init__.py").write_text("")
    (target / "src" / "order_export.py").write_text(SOURCE)
    (target / "tests" / "test_order_export.py").write_text(TEST)
    git(target, "init")
    git(target, "config", "user.name", "e2e")
    git(target, "config", "user.email", "e2e@local.invalid")
    git(target, "add", "-A")
    git(target, "commit", "-m", "base: export without currency")
    return target


def build_change(target: Path) -> Path:
    change = target / "openspec" / "changes" / "order-export-currency"
    shutil.copytree(ROOT / "docs/testing/evidence/risk-profile-demo", change)
    task = {
        "task_id": "T01", "title": "include currency in order export",
        "goal": "export_row appends the currency after amount",
        "scope": "src/order_export.py only",
        "inputs": [{"artifact": "execution-contract.md", "version": "revision:abcdef123456"}],
        "outputs": ["src/order_export.py"], "acceptance": ["export_row({'id':1,'amount':2}) == '1,2,CNY'"],
        "owner": "engineering-backend-architect", "depends_on": [], "write_set": ["src/"],
        "test_command": "python3 -m unittest tests.test_order_export -v",
        "expected_evidence": ["evidence/T01.md"], "collaboration": "serial", "status": "pending",
        "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "created"}],
    }
    graph = {"version": 1, "change": "order-export-currency", "authority": "workpad",
             "collaboration": {"mode": "serial", "rationale": "single module",
                               "platform_supports_parallel": False},
             "tasks": [task]}
    (change / "task-graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n")
    # Recompute G0/G2 baselines for this change name/target.
    workpad = change / "workpad.md"
    lines = workpad.read_text().splitlines()
    paths = V.load_gate_paths(str(ROOT))
    for i, line in enumerate(lines):
        if line.startswith(("| G0 ", "| G2 ")):
            cells = line.split("|")
            gid = cells[1].strip()
            rels = V.gate_files(paths, gid, change.name, str(target))
            if not rels:
                raise SystemExit(f"cannot resolve gate files for {gid}")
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
    ap.add_argument("--sandbox", choices=["auto", "on", "off", "docker"], default="auto")
    ap.add_argument("--test-image", default="python:3.12-slim")
    ap.add_argument("--codegraph", action="store_true")
    ap.add_argument("--tokens", type=int, default=250000)
    ap.add_argument("--tool-calls", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--evidence-dir")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    provider = PROVIDER.resolve(provider_config=args.provider_config, from_zcode=args.from_zcode,
                                provider=args.provider, model=args.model, base_url=args.base_url)
    started = time.time()
    evidence_dir = Path(args.evidence_dir).resolve() if args.evidence_dir else None
    if evidence_dir:
        evidence_dir.mkdir(parents=True, exist_ok=True)
    tmpdir = None if evidence_dir else tempfile.TemporaryDirectory()
    base = evidence_dir if evidence_dir else Path(tmpdir.name).resolve()
    try:
        for stale in (base / "business", base / "run"):
            shutil.rmtree(stale, ignore_errors=True)
        target = build_repo(base / "business")
        change = build_change(target)
        codegraph_init = None
        if args.codegraph:
            import shutil as _shutil
            exe = _shutil.which("codegraph")
            if exe:
                codegraph_init = subprocess.run([exe, "init", str(target)], capture_output=True,
                                                text=True, timeout=180)
            else:
                codegraph_init = None
        run_dir = base / "run"
        ns = argparse.Namespace(
            target=str(target), change_dir=str(change), phase="3", run_dir=str(run_dir),
            sandbox=args.sandbox, codegraph=args.codegraph, max_tasks=1, max_attempts=1,
            timeout=args.timeout, test_timeout=600, test_network=False,
            test_image=args.test_image,
            tokens=args.tokens, tool_calls=args.tool_calls, budget_tokens=0, budget_cost=0.0,
            provider=provider.provider, model=provider.model,
            provider_config=None, from_zcode=None, base_url=provider.base_url,
            resolved_provider=provider, role_map=None, json=False,
        )
        try:
            result = CTL.run_phase3(ns, target, change, run_dir)
            status, error = "PASS", ""
        except Exception as exc:  # noqa: BLE001 - report the real failure
            result = {}
            status, error = "FAIL", f"{type(exc).__name__}: {exc}"

        graph = json.loads((change / "task-graph.json").read_text(encoding="utf-8"))
        task_status = graph["tasks"][0]["status"]
        candidates = list((run_dir / "candidates").glob("T01-*.json")) if run_dir.exists() else []
        candidate = json.loads(candidates[0].read_text(encoding="utf-8")) if candidates else {}
        usage = candidate.get("usage", {})
        worker_isolation = (candidate.get("runtime") or {}).get("sandbox", {})
        codegraph = ((candidate.get("context") or {}).get("codegraph")) or {}
        base_untouched = (target / "src" / "order_export.py").read_text() == SOURCE
        branch = f"openspec/{change.name}/T01"
        shown = subprocess.run(["git", "-C", str(target), "show", f"{branch}:src/order_export.py"],
                               capture_output=True, text=True)
        audit_ok = (run_dir / "audit.jsonl").exists() and AUDIT.AuditLog(run_dir / "audit.jsonl").verify()[0]
        evidence_ok = (run_dir / "evidence.json").exists() and AUDIT.EvidenceIndex(run_dir / "evidence.json").verify()[0]
        test_isolation = None
        evidence_path = run_dir / "evidence.json"
        if evidence_path.exists():
            for entry in json.loads(evidence_path.read_text(encoding="utf-8")):
                if entry.get("kind") == "test":
                    test_isolation = entry.get("link", {}).get("isolation")
        head_sha = subprocess.run(["git", "-C", str(target), "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()
        branch_sha = subprocess.run(["git", "-C", str(target), "rev-parse", branch],
                                    capture_output=True, text=True).stdout.strip()

        report = {
            "status": status, "error": error,
            "change": change.name, "task_status": task_status,
            "provider": provider.safe(),
            "host_sandbox_availability": CTL.SANDBOX.probe(),
            "worker_isolation": worker_isolation,
            "usage": usage,
            "candidate_sha256": AUDIT.sha256_bytes(candidates[0].read_bytes()) if candidates else None,
            "base_sha": head_sha, "worktree_branch": branch, "worktree_sha": branch_sha,
            "base_tree_untouched": base_untouched,
            "worktree_has_edit": "CNY" in shown.stdout,
            "audit_verified": audit_ok, "evidence_verified": evidence_ok,
            "test_isolation_enforced": test_isolation,
            "codegraph": {"requested": bool(args.codegraph),
                          "init_rc": codegraph_init.returncode if codegraph_init else None,
                          "status": codegraph.get("status"),
                          "hits": codegraph.get("hit_count"),
                          "version": codegraph.get("version"),
                          "version_matches_pin": codegraph.get("version_matches_pin")},
            "run_dir": str(run_dir),
            "duration_s": round(time.time() - started, 2),
            "evaluated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        ok = (status == "PASS" and task_status == "review" and base_untouched
              and report["worktree_has_edit"] and audit_ok and evidence_ok)
        report["ok"] = ok
        if evidence_dir:
            (evidence_dir / "summary.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(f"E2E {'PASS' if ok else 'FAIL'}  task={task_status}  duration={report['duration_s']}s")
            for key in ("provider", "worker_isolation", "test_isolation_enforced", "usage",
                        "base_tree_untouched", "worktree_has_edit", "audit_verified",
                        "evidence_verified", "run_dir"):
                print(f"  {key}: {report[key]}")
            if error:
                print(f"  error: {error}")
        return 0 if ok else 1
    finally:
        if tmpdir is not None:
            tmpdir.cleanup()


if __name__ == "__main__":
    sys.exit(main())
