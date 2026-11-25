#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""intent 评测状态机：把运行、标签、评分、隔离、独立性拆成正交状态。

状态词表（与用户验收口径一致）：
    RUN_NOT_STARTED / RUN_PARTIAL / RUN_COMPLETE
    LABELS_NOT_APPROVED / LABELS_APPROVED
    SCORING_NOT_STARTED / SCORING_PARTIAL / SCORING_COMPLETE
    INDEPENDENT_SCORING_NOT_VERIFIED / VERIFIED
    isolation: VERIFIED / NOT VERIFIED
    overall: NOT EVALUATED / EVALUATED

只有全部前置条件成立才给 overall=EVALUATED；每项都带原因。

用法：
    python3 eval/intent/runner/intent_status.py \
      --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
      --runs-dir <runs> [--score-report <report.json>] [--out-json ...] [--out-md ...]

退出码：0 = EVALUATED；2 = NOT EVALUATED（含缺项原因）；1 = 参数/读取错误。
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intent_dataset as DS  # noqa: E402


def _run_manifest_cases(run_meta: dict) -> dict:
    cases = run_meta.get("cases")
    if isinstance(cases, dict):
        return cases
    return {k: v for k, v in run_meta.items() if k != "_meta"}


def _sha256(path: str) -> str:
    return DS.sha256_file(path)


def compute_statuses(dataset_dir: str, split: str, runs_dir: str,
                     score_report: dict | None = None) -> dict:
    manifest = DS.load_manifest(dataset_dir)
    labels = DS.load_labels(dataset_dir, split)
    expected = sorted(labels)
    elig = DS.label_eligibility(dataset_dir, split, manifest=manifest, labels=labels)

    run_manifest_path = os.path.join(runs_dir, "manifest.json")
    run_meta = {}
    run_cases: dict = {}
    if os.path.isfile(run_manifest_path):
        run_meta = DS.read_json_strict(run_manifest_path)
        run_cases = _run_manifest_cases(run_meta)

    per_case: dict[str, dict] = {}
    hash_problems = []
    ok_cases = []
    attempted = []
    for cid in expected:
        rec = run_cases.get(cid)
        if not isinstance(rec, dict):
            per_case[cid] = {"status": "MISSING_RECORD", "reason": "运行 manifest 无该案例"}
            continue
        attempted.append(cid)
        out_path = os.path.join(runs_dir, f"{cid}.md")
        if not os.path.isfile(out_path):
            per_case[cid] = {"status": "MISSING_OUTPUT", "reason": "缺输出文件"}
            continue
        want = rec.get("output_sha256")
        got = _sha256(out_path)
        if not want:
            per_case[cid] = {"status": "MISSING_OUTPUT_HASH", "reason": "manifest 缺 output_sha256"}
            hash_problems.append(f"{cid}: 缺 output_sha256")
            continue
        if got != want:
            per_case[cid] = {"status": "OUTPUT_HASH_MISMATCH",
                             "reason": f"{got} ≠ {want}"}
            hash_problems.append(f"{cid}: 输出 hash 不匹配")
            continue
        if rec.get("status") != "ok":
            per_case[cid] = {"status": "CALL_FAILED",
                             "reason": f"调用状态={rec.get('status')}"}
            continue
        per_case[cid] = {
            "status": "OK",
            "reason": "",
            "isolation_status": rec.get("isolation_status") or "NOT VERIFIED",
            "duration_ms": rec.get("duration_ms"),
            "generated_at": rec.get("generated_at"),
        }
        ok_cases.append(cid)

    unknown = sorted(set(run_cases) - set(labels))
    if unknown:
        hash_problems.append(f"runs 含数据集外案例：{unknown}")

    if not os.path.isfile(run_manifest_path):
        run_status = "RUN_NOT_STARTED"
        run_reason = "缺 runs/manifest.json"
    elif not ok_cases:
        run_status = "RUN_NOT_STARTED"
        run_reason = "没有任何案例同时满足：记录存在 + 输出存在 + 输出 hash 匹配 + 调用成功"
    elif len(ok_cases) < len(expected):
        run_status = "RUN_PARTIAL"
        run_reason = (f"{len(ok_cases)}/{len(expected)} 条有效输出；"
                      f"未完成/失败：{[c for c in expected if c not in ok_cases]}")
    else:
        run_status = "RUN_COMPLETE"
        run_reason = f"{len(ok_cases)}/{len(expected)} 条有效输出"

    run_isolation = "VERIFIED"
    iso_reasons = []
    if run_status != "RUN_COMPLETE":
        run_isolation = "NOT VERIFIED"
        iso_reasons.append("运行未完整，不能给整套隔离结论")
    for cid in ok_cases:
        if per_case[cid]["isolation_status"] != "VERIFIED":
            run_isolation = "NOT VERIFIED"
            iso_reasons.append(f"{cid}: 运行隔离={per_case[cid]['isolation_status']}")
    if not ok_cases:
        run_isolation = "NOT VERIFIED"
        iso_reasons.append("无有效运行记录")

    labels_status = "LABELS_APPROVED" if elig["eligible"] else "LABELS_NOT_APPROVED"
    labels_reason = (f"{len(elig['approved_cases'])} 条已批准" if elig["eligible"]
                     else "标签未全部 approved：" + "；".join(elig["problems"][:6]))

    if score_report is None:
        report_path = None
        score_report = None
    else:
        report_path = "<in-memory>"
    if score_report is None:
        scoring_status = "SCORING_NOT_STARTED"
        scoring_reason = "缺评分报告"
        independence_status = "INDEPENDENT_SCORING_NOT_VERIFIED"
        independence_reason = "无评分记录，无法证明评分者独立"
        scored_count = 0
        rubric_status = "NOT EXECUTED"
    else:
        layers = score_report.get("layers") or {}
        indep_layer = layers.get("independent_scoring") or {}
        independence_status = ("VERIFIED" if indep_layer.get("status") == "INDEPENDENT"
                               else "INDEPENDENT_SCORING_NOT_VERIFIED")
        independence_reason = indep_layer.get("reason") or "缺独立性证据"
        rubric_status = (layers.get("deterministic_rubric") or {}).get("status", "NOT EXECUTED")
        counts = score_report.get("case_counts") or {}
        scored_count = int(counts.get("scored") or 0)
        admissible = bool(indep_layer.get("admissible_source"))
        if not admissible:
            scoring_status = ("SCORING_PARTIAL" if scored_count > 0
                              else "SCORING_NOT_STARTED")
            scoring_reason = ("只有确定性 rubric 诊断，缺覆盖全部案例的独立评分来源"
                              if scored_count > 0 else "没有任何评分")
        elif scored_count == 0:
            scoring_status = "SCORING_NOT_STARTED"
            scoring_reason = "独立评分没有产出任何案例"
        elif scored_count < len(expected) or score_report.get("status") != "EVALUATED":
            scoring_status = "SCORING_PARTIAL"
            scoring_reason = (f"独立评分覆盖 {scored_count}/{len(expected)}；"
                              f"报告状态={score_report.get('status')}")
        else:
            scoring_status = "SCORING_COMPLETE"
            scoring_reason = f"覆盖 {scored_count}/{len(expected)}"

    missing: list[str] = []
    if run_status != "RUN_COMPLETE":
        missing.append(f"运行未完成（{run_status}）：{run_reason}")
    if labels_status != "LABELS_APPROVED":
        missing.append(f"标签未批准（{labels_status}）")
    if scoring_status != "SCORING_COMPLETE":
        missing.append(f"独立评分未完成（{scoring_status}）：{scoring_reason}")
    if independence_status != "VERIFIED":
        missing.append("独立评分未验证（INDEPENDENT_SCORING_NOT_VERIFIED）")
    if run_isolation != "VERIFIED":
        missing.append("隔离未验证（NOT VERIFIED）")
    if hash_problems:
        missing.append("哈希/案例集合问题：" + "；".join(hash_problems))

    overall = "EVALUATED" if not missing else "NOT EVALUATED"
    return {
        "dataset": manifest.get("dataset_version"),
        "split": split,
        "run": {"status": run_status, "reason": run_reason,
                "ok_cases": ok_cases, "expected_cases": expected,
                "attempted_cases": attempted, "per_case": per_case},
        "labels": {"status": labels_status, "reason": labels_reason,
                   "approved_cases": elig["approved_cases"],
                   "not_approved_cases": elig["not_approved_cases"]},
        "scoring": {"status": scoring_status, "reason": scoring_reason,
                    "scored_cases": scored_count, "rubric_status": rubric_status},
        "independence": {"status": independence_status, "reason": independence_reason},
        "isolation": {"status": run_isolation, "reason": "；".join(iso_reasons) or "全部案例隔离 VERIFIED"},
        "hash_problems": hash_problems,
        "overall": {"status": overall, "missing": missing},
        "sample_scope": {
            "expected": len(expected),
            "ok": len(ok_cases),
            "kind": "pilot" if len(expected) <= 12 else "batch",
            "note": "小样本；不得泛化为稳定能力提升",
        },
        "improvement_claim": {
            "status": "NO CLAIM",
            "reason": "缺同冻结样本上的旧版/新版盲评配对比较",
        },
    }


def render_markdown(statuses: dict) -> str:
    lines = [
        "# Intent Eval Status",
        "",
        f"- overall: **{statuses['overall']['status']}**",
        f"- run: **{statuses['run']['status']}** — {statuses['run']['reason']}",
        f"- labels: **{statuses['labels']['status']}** — {statuses['labels']['reason']}",
        f"- scoring: **{statuses['scoring']['status']}** — {statuses['scoring']['reason']}",
        f"- independence: **{statuses['independence']['status']}** — {statuses['independence']['reason']}",
        f"- isolation: **{statuses['isolation']['status']}** — {statuses['isolation']['reason']}",
        f"- sample scope: {statuses['sample_scope']['kind']} "
        f"({statuses['sample_scope']['ok']}/{statuses['sample_scope']['expected']})",
        f"- improvement claim: **{statuses['improvement_claim']['status']}**",
    ]
    if statuses["overall"]["missing"]:
        lines += ["", "## 阻塞项", ""]
        lines += [f"- {m}" for m in statuses["overall"]["missing"]]
    lines += ["", "## 逐案例运行", "",
              "| case | status | isolation | reason |",
              "|------|--------|-----------|--------|"]
    for cid, rec in statuses["run"]["per_case"].items():
        lines.append(f"| {cid} | {rec.get('status')} | {rec.get('isolation_status', '-')} | "
                     f"{rec.get('reason', '')} |")
    lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="intent 评测状态机")
    ap.add_argument("--dataset-dir", required=True)
    ap.add_argument("--split", choices=("dev", "holdout"), required=True)
    ap.add_argument("--runs-dir", required=True)
    ap.add_argument("--score-report", default="")
    ap.add_argument("--out-json", default="")
    ap.add_argument("--out-md", default="")
    args = ap.parse_args(argv)
    report = None
    if args.score_report:
        try:
            report = DS.read_json_strict(args.score_report)
        except (OSError, ValueError) as exc:
            print(f"FAIL: 评分报告不可读：{exc}", file=sys.stderr)
            return 1
    try:
        statuses = compute_statuses(args.dataset_dir, args.split, args.runs_dir,
                                    score_report=report)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    if args.out_json:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
        with open(args.out_json, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(statuses, ensure_ascii=False, indent=2) + "\n")
    if args.out_md:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_md)), exist_ok=True)
        with open(args.out_md, "w", encoding="utf-8") as fh:
            fh.write(render_markdown(statuses))
    print(json.dumps(statuses, ensure_ascii=False, indent=2))
    return 0 if statuses["overall"]["status"] == "EVALUATED" else 2


if __name__ == "__main__":
    sys.exit(main())
