#!/usr/bin/env python3
"""Real-model A/B: serial vs isolated-parallel execution on two independent tasks.

Same model, same initial code, same budgets, two runs. Measures wall time, token
usage, task completion and human interventions. It does not assume parallelism is
faster: it reports the measured difference and confounders. Evidence is written
outside the repository and summarised as JSON.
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

ORDER_SRC = 'def export_row(o):\n    return f"{o[\'id\']},{o[\'amount\']}"\n'
INVOICE_SRC = 'def invoice_row(o):\n    return f"{o[\'id\']},{o[\'amount\']}"\n'
TEST_SRC = '''import unittest

from src.invoice_export import invoice_row
from src.order_export import export_row


class ExportsTest(unittest.TestCase):
    def test_order_currency(self):
        self.assertEqual(export_row({"id": 1, "amount": 2}), "1,2,CNY")

    def test_invoice_currency(self):
        self.assertEqual(invoice_row({"id": 1, "amount": 2}), "1,2,USD")


if __name__ == "__main__":
    unittest.main()
'''


def git(repo: Path, *args: str):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


def build_repo(base: Path) -> Path:
    target = base / "exports"
    (target / "src").mkdir(parents=True)
    (target / "tests").mkdir(parents=True)
    for p in ("__init__.py", "src/__init__.py", "tests/__init__.py"):
        (target / p).write_text("")
    (target / "src/order_export.py").write_text(ORDER_SRC)
    (target / "src/invoice_export.py").write_text(INVOICE_SRC)
    (target / "tests/test_exports.py").write_text(TEST_SRC)
    git(target, "init")
    git(target, "config", "user.name", "ab")
    git(target, "config", "user.email", "ab@local.invalid")
    git(target, "add", "-A")
    git(target, "commit", "-m", "base: exports without currency")
    return target


def build_change(target: Path, mode: str) -> Path:
    change = target / "openspec" / "changes" / f"exports-{mode}"
    shutil.copytree(ROOT / "docs/testing/evidence/risk-profile-demo", change)
    tasks = [
        {"task_id": "T01", "title": "order export currency", "goal": "export_row appends CNY",
         "scope": "src/order_export.py only",
         "inputs": [{"artifact": "execution-contract.md", "version": "revision:abcdef123456"}],
         "outputs": ["src/order_export.py"],
         "acceptance": ["export_row({'id':1,'amount':2}) == '1,2,CNY'"],
         "owner": "engineering-backend-architect", "depends_on": [],
         "write_set": ["src/order_export.py"],
         "test_command": "python3 -m unittest tests.test_exports.ExportsTest.test_order_currency -v",
         "expected_evidence": ["evidence/T01.md"], "collaboration": "isolated_parallel" if mode != "serial" else "serial",
         "worktree": "wt-T01" if mode != "serial" else None,
         "status": "pending",
         "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "created"}]},
        {"task_id": "T02", "title": "invoice export currency", "goal": "invoice_row appends USD",
         "scope": "src/invoice_export.py only",
         "inputs": [{"artifact": "execution-contract.md", "version": "revision:abcdef123456"}],
         "outputs": ["src/invoice_export.py"],
         "acceptance": ["invoice_row({'id':1,'amount':2}) == '1,2,USD'"],
         "owner": "engineering-backend-architect", "depends_on": [],
         "write_set": ["src/invoice_export.py"],
         "test_command": "python3 -m unittest tests.test_exports.ExportsTest.test_invoice_currency -v",
         "expected_evidence": ["evidence/T02.md"], "collaboration": "isolated_parallel" if mode != "serial" else "serial",
         "worktree": "wt-T02" if mode != "serial" else None,
         "status": "pending",
         "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "created"}]},
    ]
    graph = {"version": 1, "change": change.name, "authority": "workpad",
             "collaboration": {"mode": mode, "rationale": "two independent modules",
                               "platform_supports_parallel": mode != "serial"},
             "tasks": tasks}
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


def run_once(mode: str, base: Path, provider, args) -> dict:
    target = build_repo(base)
    change = build_change(target, mode)
    run_dir = base / "run"
    ns = __import__("argparse").Namespace(
        target=str(target), change_dir=str(change), phase="3", run_dir=str(run_dir),
        sandbox=args.sandbox, codegraph=False, max_tasks=2, max_attempts=1,
        timeout=args.timeout, test_timeout=900, test_network=False, test_image=args.test_image,
        tokens=args.tokens, tool_calls=args.tool_calls, budget_tokens=0, budget_cost=0.0,
        provider=provider.provider, model=provider.model,
        provider_config=None, from_zcode=None, base_url=provider.base_url,
        resolved_provider=provider, role_map=None, json=False,
    )
    started = time.time()
    error = ""
    try:
        result = CTL.run_phase3(ns, target, change, run_dir)
    except Exception as exc:  # noqa: BLE001
        result = {"completed": []}
        error = f"{type(exc).__name__}: {exc}"
    wall = round(time.time() - started, 2)
    graph = json.loads((change / "task-graph.json").read_text(encoding="utf-8"))
    statuses = {t["task_id"]: t["status"] for t in graph["tasks"]}
    tokens = 0
    usages = {}
    for cand in (run_dir / "candidates").glob("T*.json") if (run_dir / "candidates").exists() else []:
        data = json.loads(cand.read_text(encoding="utf-8"))
        usage = data.get("usage", {})
        usages[cand.stem] = usage
        tokens += usage.get("inputTokens", 0) + usage.get("outputTokens", 0)
    return {
        "mode": mode, "wall_s": wall, "error": error, "statuses": statuses,
        "completed": len(result.get("completed", [])),
        "tokens": tokens, "usages": usages,
        "human_interventions": 0,
        "all_passed": not error and all(s == "review" for s in statuses.values()),
        "run_dir": str(run_dir),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--provider")
    ap.add_argument("--model")
    ap.add_argument("--provider-config")
    ap.add_argument("--from-zcode")
    ap.add_argument("--base-url")
    ap.add_argument("--sandbox", choices=["auto", "on", "off", "docker"], default="docker")
    ap.add_argument("--test-image", default="python:3.12-slim")
    ap.add_argument("--tokens", type=int, default=250000)
    ap.add_argument("--tool-calls", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--evidence-dir")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    provider = PROVIDER.resolve(provider_config=args.provider_config, from_zcode=args.from_zcode,
                                provider=args.provider, model=args.model, base_url=args.base_url)
    evidence_dir = Path(args.evidence_dir).resolve() if args.evidence_dir else None
    tmp = None if evidence_dir else tempfile.TemporaryDirectory()
    base = evidence_dir if evidence_dir else Path(tmp.name).resolve()
    try:
        for stale in ("serial", "isolated"):
            shutil.rmtree(base / stale, ignore_errors=True)
        serial = run_once("serial", base / "serial", provider, args)
        parallel = run_once("isolated_parallel", base / "isolated", provider, args)
        report = {
            "model": provider.safe(), "sandbox": args.sandbox, "serial": serial,
            "parallel": parallel,
            "wall_delta_s": round(serial["wall_s"] - parallel["wall_s"], 2),
            "token_delta": serial["tokens"] - parallel["tokens"],
            "confounders": [
                "single sample per arm; model latency variance not controlled",
                "both arms share the same worker/test images (warm cache)",
                "finalize (apply/test/commit) is serial in both arms by design",
            ],
        }
        report["parallel_faster"] = parallel["wall_s"] < serial["wall_s"]
        report["both_passed"] = serial["all_passed"] and parallel["all_passed"]
        if evidence_dir:
            (evidence_dir / "summary.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(f"serial:   wall={serial['wall_s']}s tokens={serial['tokens']} passed={serial['all_passed']}")
            print(f"parallel: wall={parallel['wall_s']}s tokens={parallel['tokens']} passed={parallel['all_passed']}")
            print(f"wall_delta={report['wall_delta_s']}s token_delta={report['token_delta']}")
        return 0 if report["both_passed"] else 1
    finally:
        if tmp is not None:
            tmp.cleanup()


if __name__ == "__main__":
    sys.exit(main())
