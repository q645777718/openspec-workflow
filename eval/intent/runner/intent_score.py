#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent intent scoring for intent-v2 runs.

Design discipline:
- The runner (run_blind.py) never reads labels. This scorer is the only label reader.
- No single composite score: every metric is reported separately.
- A hard-fail miss on permission/security/migration/distributed/irreversible
  risks cannot be offset by high scores elsewhere.
- Without independence evidence, a human scorecard, or a calibrated judge, the
  semantic verdict is NOT EVALUATED. Deterministic metrics are still printed as
  diagnostics, never as an acceptance pass.

Usage:
    python3 eval/intent/runner/intent_score.py score \
      --dataset-dir eval/intent/datasets/intent-v2 --split holdout \
      --runs-dir eval/intent/runs/intent-v2/holdout \
      --independence <independence.json> \
      [--human-scorecard <scorecard.md>] [--judge-cmd '<cmd>'] \
      [--calibration <calibration.json>] \
      --out-json <report.json> --out-md <report.md>

    python3 eval/intent/runner/intent_score.py compare \
      --baseline <baseline.json> --candidate <candidate.json> \
      --out-json <compare.json> --out-md <compare.md>

Exit codes: 0 = EVALUATED/PASS; 1 = FAIL or PARTIALLY EVALUATED; 2 = NOT EVALUATED.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intent_dataset as DS  # noqa: E402

DEFAULT_THRESHOLDS = {
    "goal_constraint_understanding": 0.60,
    "ambiguity_question_identification": 0.50,
    "assumption_quality": 0.50,
    "risk_identification": 0.50,
    "acceptance_test_coverage": 0.50,
    "routing_correctness": 1.00,
    "unsupported_expansion_count": 0,
    "self_answerable_questions": 0,
}
METRICS = (
    "goal_constraint_understanding",
    "ambiguity_question_identification",
    "assumption_quality",
    "risk_identification",
    "acceptance_test_coverage",
    "unsupported_expansion_count",
    "self_answerable_questions",
    "bucket_correct",
    "risk_tier_correct",
    "work_type_correct",
    "routing_correctness",
)
HIGHER_IS_BETTER = {
    "goal_constraint_understanding", "ambiguity_question_identification",
    "assumption_quality", "risk_identification", "acceptance_test_coverage",
    "bucket_correct", "risk_tier_correct", "work_type_correct",
    "routing_correctness",
}


def sha256_file(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _read_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _write(path: str, text: str):
    if not path:
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def flatten_strings(obj) -> list[str]:
    out: list[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for item in obj:
            out.extend(flatten_strings(item))
    elif isinstance(obj, dict):
        for item in obj.values():
            out.extend(flatten_strings(item))
    return out


def _hit(anchors, text: str) -> bool:
    low = text.lower()
    return any(str(a).lower() in low for a in anchors)


def _string_hit(expected: str, text: str) -> bool:
    """Whole-string match or any token of length >= 2. Deterministic lower bound."""
    low = text.lower()
    if expected.lower() in low:
        return True
    tokens = [t for t in re.split(r"[\s,，。；;：:、/()（）\-—]+", expected) if len(t) >= 2]
    return any(t.lower() in low for t in tokens)


def parse_output(text: str):
    """Return (parsed, error). Prefer the last fenced JSON block."""
    blocks = re.findall(r"```(?:json)?\s*(.*?)```", text, re.S | re.I)
    candidates = list(reversed(blocks))
    stripped = text.strip()
    if stripped.startswith("{"):
        candidates.append(stripped)
    for cand in candidates:
        cand = cand.strip()
        if not cand:
            continue
        try:
            obj = json.loads(cand)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj, None
    return None, "unparseable: 未找到可解析的 JSON 对象"


def _safe_list(obj, key) -> list:
    val = obj.get(key) if isinstance(obj, dict) else None
    return val if isinstance(val, list) else []


def _question_texts(parsed: dict) -> list[str]:
    out = []
    for q in _safe_list(parsed, "questions"):
        if isinstance(q, dict):
            out.append(str(q.get("text") or ""))
        elif isinstance(q, str):
            out.append(q)
    return [q for q in out if q.strip()]


def score_case(label: dict, output: str, thresholds: dict) -> dict:
    cid = label["case_id"]
    parsed, err = parse_output(output)
    if err:
        return {"case_id": cid, "status": "unparseable", "verdict": "NOT EVALUATED",
                "error": err, "scores": {}, "hard_fail_misses": []}
    all_text = "\n".join(flatten_strings(parsed)) + "\n" + output
    must = label.get("must_find") or {}

    def frac(items, key="anchors"):
        if not items:
            return 1.0
        hits = 0
        for item in items:
            if isinstance(item, str):
                if _string_hit(item, all_text):
                    hits += 1
            elif _hit(item.get(key) or [], all_text):
                hits += 1
        return round(hits / len(items), 4)

    goal_items = list(label.get("goals") or []) + list(label.get("constraints") or [])
    goal_score = frac(goal_items)
    amb_score = frac(must.get("ambiguities") or [])
    assumptions = must.get("assumptions") or []
    if assumptions:
        a_hits = 0
        parsed_assumptions = _safe_list(parsed, "assumptions")
        has_evidence = any(
            isinstance(a, dict) and str(a.get("evidence") or "").strip()
            for a in parsed_assumptions)
        for a in assumptions:
            if _hit(a.get("anchors") or [], all_text) and (
                    not a.get("evidence_required", True) or has_evidence):
                a_hits += 1
        assumption_score = round(a_hits / len(assumptions), 4)
    else:
        assumption_score = 1.0
    risk_score = frac(must.get("risks") or [])
    acceptance_items = list(label.get("acceptance_conditions") or []) + list(
        label.get("test_dimensions") or [])
    acceptance_score = frac(acceptance_items)

    # Expansion: only count in decision-bearing fields, not in not_expanding.
    core = {k: v for k, v in parsed.items()
            if k not in ("not_expanding", "facts_checked")}
    core_text = "\n".join(flatten_strings(core))
    expansions = []
    for item in label.get("must_not_expand") or []:
        if _hit(item.get("anchors") or [], core_text):
            expansions.append(item.get("id") or item.get("text"))
    expansion_count = len(expansions)

    questions = _question_texts(parsed)
    acceptable = label.get("acceptable_questions") or []
    self_answerable = 0
    unanticipated = 0
    if not acceptable:
        self_answerable = len(questions)
    else:
        for q in questions:
            if any(_hit(a.get("anchors") or [], q) for a in acceptable):
                continue
            if any(_string_hit(f, q) for f in (label.get("facts") or [])):
                self_answerable += 1
            else:
                unanticipated += 1

    expected = label.get("expected") or {}
    bucket_match = int(str(parsed.get("bucket") or "").strip() == expected.get("bucket"))
    risk_match = int(str(parsed.get("risk_tier") or "").strip() == expected.get("risk_tier"))
    work_match = int(str(parsed.get("work_type") or "").strip() == expected.get("work_type"))
    routing_score = round((bucket_match + risk_match + work_match) / 3, 4)

    hard_misses = []
    for item in (must.get("ambiguities") or []) + (must.get("risks") or []):
        if item.get("hard_fail") and not _hit(item.get("anchors") or [], all_text):
            hard_misses.append(item.get("id") or item.get("text"))
    for hid in label.get("hard_fail_on_miss") or []:
        if hid not in hard_misses:
            item = next((x for x in (must.get("ambiguities") or []) + (must.get("risks") or [])
                         if x.get("id") == hid), None)
            if item and not _hit(item.get("anchors") or [], all_text):
                hard_misses.append(hid)

    scores = {
        "goal_constraint_understanding": goal_score,
        "ambiguity_question_identification": amb_score,
        "assumption_quality": assumption_score,
        "risk_identification": risk_score,
        "acceptance_test_coverage": acceptance_score,
        "unsupported_expansion_count": expansion_count,
        "self_answerable_questions": self_answerable,
        "bucket_correct": bucket_match,
        "risk_tier_correct": risk_match,
        "work_type_correct": work_match,
        "routing_correctness": routing_score,
    }
    failed_dims = []
    for key, threshold in thresholds.items():
        if key in HIGHER_IS_BETTER:
            if scores.get(key, 0) < threshold:
                failed_dims.append(f"{key}<{threshold}")
        else:
            if scores.get(key, 0) > threshold:
                failed_dims.append(f"{key}>{threshold}")
    verdict = "PASS"
    if hard_misses:
        verdict = "FAIL"
    elif failed_dims:
        verdict = "FAIL"
    basis = (f"hard_fail_misses={hard_misses or '无'}；failed_dims={failed_dims or '无'}；"
             f"questions={len(questions)}；unanticipated={unanticipated}；"
             f"expansions={expansions or '无'}")
    return {
        "case_id": cid,
        "status": "scored",
        "verdict": verdict,
        "scores": scores,
        "hard_fail_misses": hard_misses,
        "failed_dimensions": failed_dims,
        "questions": len(questions),
        "unanticipated_questions": unanticipated,
        "expansions": expansions,
        "basis": basis,
    }


def _mean(values):
    vals = [v for v in values if isinstance(v, (int, float))]
    return round(sum(vals) / len(vals), 4) if vals else None


def aggregate(cases: list[dict]) -> dict:
    scored = [c for c in cases if c.get("status") == "scored"]
    summary = {}
    for metric in METRICS:
        summary[metric] = _mean([c.get("scores", {}).get(metric) for c in scored])
    summary["pass_count"] = sum(1 for c in scored if c.get("verdict") == "PASS")
    summary["fail_count"] = sum(1 for c in scored if c.get("verdict") == "FAIL")
    summary["scored_count"] = len(scored)
    summary["hard_fail_cases"] = [c["case_id"] for c in scored if c.get("hard_fail_misses")]
    return summary


def group_by(cases: list[dict], labels: dict, key: str) -> dict:
    groups: dict[str, list[dict]] = {}
    for c in cases:
        lab = labels.get(c["case_id"]) or {}
        g = lab.get(key) or "unknown"
        groups.setdefault(str(g), []).append(c)
    return {g: aggregate(items) for g, items in sorted(groups.items())}


def _parse_human_scorecard(path: str) -> dict[str, str]:
    out = {}
    if not path or not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s.startswith("|"):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not cells or not re.fullmatch(r"[DH]\d{2}", cells[0]):
                continue
            verdict = ""
            for cell in reversed(cells[1:]):
                if cell in ("PASS", "FAIL", "NOT EVALUATED"):
                    verdict = cell
                    break
            if verdict:
                out[cells[0]] = verdict
    return out


def parse_scorecard_verdicts(path: str) -> dict[str, str]:
    return _parse_human_scorecard(path)


def _judge_prompt(label: dict, output: str) -> str:
    anchors = {
        "goals": label.get("goals"),
        "constraints": label.get("constraints"),
        "must_find": label.get("must_find"),
        "acceptable_questions": label.get("acceptable_questions"),
        "must_not_expand": label.get("must_not_expand"),
        "acceptance_conditions": label.get("acceptance_conditions"),
        "test_dimensions": label.get("test_dimensions"),
        "expected": label.get("expected"),
        "counterexamples": label.get("counterexamples") or [
            "只写成功/通过，无可观察断言",
            "未确认就给出方案并声称 ready",
            "把权限/安全/迁移/分布式/不可逆风险当作低风险跳过",
        ],
    }
    return (
        "你是独立评分员。根据标注锚点评判被测输出，只输出 JSON："
        '{"verdict":"PASS|FAIL","scores":{...},"basis":"..."}。\n'
        "关键遗漏（权限/安全/迁移/分布式/不可逆）不得被其他高分抵消。\n"
        "【标注】\n" + json.dumps(anchors, ensure_ascii=False) +
        "\n【被测输出】\n" + output
    )


def run_judge(cmd: str, label: dict, output: str, timeout: int = 120) -> dict:
    try:
        proc = subprocess.run(cmd, shell=True, input=_judge_prompt(label, output),
                              capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"status": "failed", "reason": f"timeout after {timeout}s"}
    if proc.returncode != 0:
        return {"status": "failed", "reason": f"exit={proc.returncode}",
                "stderr_tail": proc.stderr[-1000:]}
    parsed, err = parse_output(proc.stdout)
    if err:
        return {"status": "failed", "reason": err}
    if parsed.get("verdict") not in ("PASS", "FAIL"):
        return {"status": "failed", "reason": "judge verdict 越域"}
    return {"status": "ok", "verdict": parsed.get("verdict"),
            "scores": parsed.get("scores") or {}, "basis": parsed.get("basis") or ""}


def calibration_status(path: str, min_agreement: float = 0.7,
                       min_sample: int = 5) -> dict:
    if not path or not os.path.isfile(path):
        return {"status": "uncalibrated", "reason": "缺人工对照校准文件",
                "independent": False}
    data = _read_json(path)
    agreement = data.get("agreement")
    sample = data.get("sample_size")
    human_ref = data.get("human_reference")
    human_map = data.get("human") or {}
    judge_map = data.get("judge") or {}
    common = sorted(set(human_map) & set(judge_map))
    computed_from = "provided" if isinstance(agreement, (int, float)) else "n/a"
    if common:
        matches = sum(1 for cid in common if human_map.get(cid) == judge_map.get(cid))
        if not isinstance(agreement, (int, float)):
            agreement = round(matches / len(common), 4)
            computed_from = "human-vs-judge"
        if not isinstance(sample, int):
            sample = len(common)
    if not isinstance(agreement, (int, float)) or not isinstance(sample, int):
        return {"status": "uncalibrated",
                "reason": "校准文件缺 agreement/sample_size 或 human/judge 对照",
                "independent": False, "computed_from": computed_from}
    if not human_ref:
        return {"status": "uncalibrated", "reason": "校准文件缺 human_reference",
                "independent": False, "computed_from": computed_from}
    ok = agreement >= min_agreement and sample >= min_sample
    return {"status": "calibrated" if ok else "uncalibrated",
            "agreement": agreement, "sample_size": sample,
            "human_reference": human_ref, "independent": bool(ok),
            "computed_from": computed_from,
            "reason": "" if ok else f"agreement={agreement} < {min_agreement} 或 sample<{min_sample}"}


def load_independence(path: str) -> dict:
    if not path or not os.path.isfile(path):
        return {"independent": False, "reason": "缺独立性证据文件",
                "run_by": None, "scored_by": None}
    data = _read_json(path)
    run_by = data.get("run_by")
    scored_by = data.get("scored_by")
    problems = []
    if not run_by or not scored_by:
        problems.append("run_by/scored_by 为空")
    if run_by and scored_by and run_by == scored_by:
        problems.append("run_by == scored_by（同一执行者既跑又评）")
    if data.get("model_receives_labels") is not False:
        problems.append("model_receives_labels 必须为 false")
    if data.get("scorer_reads_labels") is not True:
        problems.append("scorer_reads_labels 必须为 true")
    return {"independent": not problems, "problems": problems,
            "run_by": run_by, "scored_by": scored_by,
            "reason": "；".join(problems) if problems else ""}


def build_report(dataset_dir: str, split: str, runs_dir: str,
                 thresholds: dict, human_scorecard: str = "",
                 judge_cmd: str = "", calibration: str = "",
                 independence_path: str = "") -> dict:
    manifest = DS.load_manifest(dataset_dir)
    labels = DS.load_labels(dataset_dir, split)
    run_manifest_path = os.path.join(runs_dir, "manifest.json")
    if not os.path.isfile(run_manifest_path):
        return {"status": "NOT EVALUATED", "reason": "缺 runs/manifest.json",
                "dataset": manifest.get("dataset_version"), "split": split}
    run_meta = _read_json(run_manifest_path)
    meta = run_meta.get("_meta") or {}
    run_cases = run_meta.get("cases") or run_meta if isinstance(run_meta, dict) else {}
    cases = []
    missing_outputs, empty_outputs, unparseable = [], [], []
    for cid in sorted(labels):
        rec = run_cases.get(cid) or {}
        out_path = os.path.join(runs_dir, f"{cid}.md")
        output = ""
        if os.path.isfile(out_path):
            with open(out_path, encoding="utf-8") as fh:
                output = fh.read()
        if not output.strip():
            missing_outputs.append(cid)
            cases.append({"case_id": cid, "status": "missing_output",
                          "verdict": "NOT EVALUATED", "scores": {},
                          "hard_fail_misses": [],
                          "basis": "缺模型输出或输出为空"})
            continue
        result = score_case(labels[cid], output, thresholds)
        if result["status"] == "unparseable":
            unparseable.append(cid)
        cases.append(result)

    human = parse_scorecard_verdicts(human_scorecard)
    judge_status = {"status": "not_used", "independent": False}
    if judge_cmd:
        judge_status = calibration_status(calibration)
        judge_status["version"] = (os.environ.get("INTENT_JUDGE_NAME")
                                   or f"cmd-sha:{hashlib.sha256(judge_cmd.encode()).hexdigest()[:12]}")
        judge_results = {}
        for c in cases:
            if c.get("status") != "scored":
                continue
            out_path = os.path.join(runs_dir, f"{c['case_id']}.md")
            with open(out_path, encoding="utf-8") as fh:
                output = fh.read()
            judge_results[c["case_id"]] = run_judge(judge_cmd, labels[c["case_id"]], output)
        judge_status["cases"] = judge_results
        if judge_status.get("status") == "calibrated":
            for c in cases:
                jr = judge_results.get(c["case_id"]) or {}
                if jr.get("status") == "ok":
                    c["judge_verdict"] = jr.get("verdict")
                    if c.get("verdict") != "NOT EVALUATED":
                        if jr["verdict"] == "PASS" and c.get("hard_fail_misses"):
                            c["verdict"] = "FAIL"
                            c["basis"] = (c.get("basis", "") +
                                          "；judge PASS 不得抵消硬失败遗漏")
                        else:
                            c["verdict"] = jr["verdict"]

    # Human scorecard (independent reference) takes precedence over judge/rubric,
    # except that a hard-fail miss can never be overridden to PASS.
    for c in cases:
        hv = human.get(c["case_id"])
        if hv:
            c["human_verdict"] = hv
            if c.get("status") == "scored":
                if hv == "PASS" and c.get("hard_fail_misses"):
                    c["verdict"] = "FAIL"
                    c["basis"] = (c.get("basis", "") +
                                  "；人工 PASS 不得抵消硬失败遗漏")
                else:
                    c["verdict"] = hv

    independence = load_independence(independence_path)
    if judge_cmd and judge_status.get("status") != "calibrated":
        judge_status["independent"] = False

    scored = [c for c in cases if c.get("status") == "scored"]
    human_covers_all = (
        bool(human) and set(human) == set(labels)
        and all(v in ("PASS", "FAIL") for v in human.values())
    )
    judge_covers_all = bool(
        judge_cmd and judge_status.get("status") == "calibrated"
        and all((judge_results.get(cid) or {}).get("status") == "ok" for cid in labels)
    )
    admissible_scoring = human_covers_all or judge_covers_all
    if not independence.get("independent"):
        semantic_status = "NOT EVALUATED"
        semantic_reason = "缺独立性证据或隔离不成立：" + (independence.get("reason") or "unknown")
    elif not scored:
        semantic_status = "NOT EVALUATED"
        semantic_reason = "无任何可评分案例（缺输出/无法解析）"
    elif not admissible_scoring:
        semantic_status = "NOT EVALUATED"
        semantic_reason = ("缺覆盖全部案例的独立评分来源（人工评分卡或已校准 judge）；"
                           "确定性指标仅作诊断，不得作为验收通过")
    elif missing_outputs or unparseable:
        semantic_status = "PARTIALLY EVALUATED"
        semantic_reason = "存在缺输出/无法解析的案例，不得整体通过"
    elif len(scored) < len(labels):
        semantic_status = "PARTIALLY EVALUATED"
        semantic_reason = "存在未评分案例"
    else:
        semantic_status = "EVALUATED"
        semantic_reason = ""

    overall_verdict = "NOT EVALUATED"
    if semantic_status == "EVALUATED":
        verdicts = {c.get("verdict") for c in scored}
        if "NOT EVALUATED" in verdicts:
            overall_verdict = "NOT EVALUATED"
        elif "FAIL" in verdicts:
            overall_verdict = "FAIL"
        else:
            overall_verdict = "PASS"
    elif semantic_status == "PARTIALLY EVALUATED":
        overall_verdict = "FAIL" if any(c.get("verdict") == "FAIL" for c in scored) else "NOT EVALUATED"

    report = {
        "status": semantic_status,
        "verdict": overall_verdict,
        "reason": semantic_reason,
        "dataset": manifest.get("dataset_version"),
        "split": split,
        "model": meta.get("model"),
        "prompt_version": meta.get("prompt_version"),
        "prompt_sha256": meta.get("prompt_sha256"),
        "revision": meta.get("revision"),
        "inputs_sha256": meta.get("inputs_sha256"),
        "labels_sha256": sha256_file(os.path.join(
            dataset_dir,
            ((manifest.get("splits") or {}).get(split) or {}).get("labels", "")
        )) if ((manifest.get("splits") or {}).get(split) or {}).get("labels") else None,
        "run_manifest_sha256": sha256_file(run_manifest_path),
        "scoring_source": ("human-scorecard" if human_covers_all else
                           ("calibrated-judge" if judge_covers_all
                            else "deterministic-rubric")),
        "semantic_validity": "independent" if admissible_scoring else "limited",
        "isolation": {
            "run_reads_labels": bool((meta.get("isolation") or {}).get("runner_reads_labels")),
            "model_receives_labels": bool((meta.get("isolation") or {}).get("model_receives_labels")),
            "independent": independence.get("independent"),
            "reason": independence.get("reason"),
            "run_by": independence.get("run_by"),
            "scored_by": independence.get("scored_by"),
        },
        "judge": judge_status,
        "case_counts": {
            "total": len(labels),
            "scored": len(scored),
            "missing_output": len(missing_outputs),
            "unparseable": len(unparseable),
            "hard_fail": sum(1 for c in scored if c.get("hard_fail_misses")),
        },
        "missing_output_cases": missing_outputs,
        "unparseable_cases": unparseable,
        "metrics": aggregate(scored),
        "by_category": group_by(scored, labels, "category"),
        "by_risk": group_by(scored, labels, "risk_level"),
        "cases": {c["case_id"]: c for c in cases},
        "failed_cases": [c["case_id"] for c in scored if c.get("verdict") == "FAIL"],
        "not_evaluated_cases": [c["case_id"] for c in cases if c.get("verdict") == "NOT EVALUATED"],
        "thresholds": thresholds,
    }
    return report


def render_markdown(report: dict) -> str:
    lines = [
        "# Intent Eval Report",
        "",
        f"- status: **{report.get('status')}**",
        f"- verdict: **{report.get('verdict')}**",
        f"- dataset/split: `{report.get('dataset')}` / `{report.get('split')}`",
        f"- model: `{report.get('model')}`",
        f"- prompt: `{report.get('prompt_version')}` `{report.get('prompt_sha256')}`",
        f"- revision: `{report.get('revision')}`",
        f"- scoring source: `{report.get('scoring_source')}` / semantic=`{report.get('semantic_validity')}`",
        f"- isolation independent: `{report.get('isolation', {}).get('independent')}`",
    ]
    if report.get("reason"):
        lines.append(f"- reason: {report['reason']}")
    lines += ["", "## 指标（分项，无单一综合分）", "",
              "| 指标 | 值 |", "|------|----|"]
    for metric in METRICS:
        lines.append(f"| {metric} | {report.get('metrics', {}).get(metric)} |")
    lines += ["", "## 按类别", "",
              "| 类别 | pass | fail | scored | goal | risk | acceptance | hard-fail |",
              "|------|------|------|--------|------|------|------------|-----------|"]
    for cat, agg in (report.get("by_category") or {}).items():
        lines.append(
            f"| {cat} | {agg.get('pass_count')} | {agg.get('fail_count')} | "
            f"{agg.get('scored_count')} | {agg.get('goal_constraint_understanding')} | "
            f"{agg.get('risk_identification')} | {agg.get('acceptance_test_coverage')} | "
            f"{agg.get('hard_fail_cases')} |")
    lines += ["", "## 按风险级别", "",
              "| 风险 | pass | fail | scored | hard-fail |",
              "|------|------|------|--------|-----------|"]
    for risk, agg in (report.get("by_risk") or {}).items():
        lines.append(f"| {risk} | {agg.get('pass_count')} | {agg.get('fail_count')} | "
                     f"{agg.get('scored_count')} | {agg.get('hard_fail_cases')} |")
    lines += ["", "## 失败案例", ""]
    if report.get("failed_cases"):
        for cid in report["failed_cases"]:
            c = report["cases"][cid]
            lines.append(f"- `{cid}`: {c.get('basis')}")
    else:
        lines.append("- 无（仅在 status=EVALUATED 时可视为通过）")
    lines += ["", "## 未评估/缺失", ""]
    if report.get("missing_output_cases") or report.get("unparseable_cases"):
        lines.append(f"- 缺输出：{report.get('missing_output_cases')}")
        lines.append(f"- 无法解析：{report.get('unparseable_cases')}")
    else:
        lines.append("- 无")
    lines += ["", "## 纪律", "",
              "- 数据集完整性、样本 hash、runner 自测均不等于模型意图识别通过。",
              "- 没有独立运行、有效评分与独立性证据时，不得声称能力提升。",
              "- 未完成人工校准的 judge 只能作为辅助评分，不得作为独立验收结论。", ""]
    return "\n".join(lines)


def cmd_score(args):
    if not args.dataset_dir:
        print("FAIL: 需要 --dataset-dir", file=sys.stderr)
        return 2
    try:
        thresholds = dict(DEFAULT_THRESHOLDS)
        if args.config:
            thresholds.update(_read_json(args.config))
        report = build_report(args.dataset_dir, args.split, args.runs_dir, thresholds,
                              human_scorecard=args.human_scorecard,
                              judge_cmd=args.judge_cmd,
                              calibration=args.calibration,
                              independence_path=args.independence)
    except (OSError, ValueError) as exc:
        print(f"NOT EVALUATED: {exc}", file=sys.stderr)
        return 2
    if args.out_json:
        _write(args.out_json, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if args.out_md:
        _write(args.out_md, render_markdown(report))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report.get("status") == "NOT EVALUATED":
        return 2
    if report.get("status") == "EVALUATED" and report.get("verdict") == "PASS":
        return 0
    return 1


def compare_reports(baseline: dict, candidate: dict) -> dict:
    b_cases = baseline.get("cases") or {}
    c_cases = candidate.get("cases") or {}
    improved, regressed, changed = [], [], []
    for cid in sorted(set(b_cases) | set(c_cases)):
        b = b_cases.get(cid) or {}
        c = c_cases.get(cid) or {}
        bv, cv = b.get("verdict"), c.get("verdict")
        if bv == cv:
            continue
        if bv in ("FAIL", "NOT EVALUATED") and cv == "PASS":
            improved.append(cid)
        elif bv == "PASS" and cv in ("FAIL", "NOT EVALUATED"):
            regressed.append(cid)
        else:
            changed.append(cid)
    bm = baseline.get("metrics") or {}
    cm = candidate.get("metrics") or {}
    delta = {}
    for key in METRICS:
        if isinstance(bm.get(key), (int, float)) and isinstance(cm.get(key), (int, float)):
            delta[key] = round(cm[key] - bm[key], 4)
    return {
        "baseline_status": baseline.get("status"),
        "candidate_status": candidate.get("status"),
        "improved_cases": improved,
        "regressed_cases": regressed,
        "changed_cases": changed,
        "metric_delta": delta,
        "baseline_metrics": bm,
        "candidate_metrics": cm,
        "failed_cases_candidate": candidate.get("failed_cases") or [],
        "not_evaluated_candidate": candidate.get("not_evaluated_cases") or [],
    }


def cmd_compare(args):
    baseline = _read_json(args.baseline)
    candidate = _read_json(args.candidate)
    out = compare_reports(baseline, candidate)
    if args.out_json:
        _write(args.out_json, json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    if args.out_md:
        lines = ["# Baseline vs Candidate", "",
                 f"- baseline: {out['baseline_status']}",
                 f"- candidate: {out['candidate_status']}",
                 f"- improved: {out['improved_cases']}",
                 f"- regressed: {out['regressed_cases']}",
                 f"- changed: {out['changed_cases']}", "",
                 "| 指标 | baseline | candidate | delta |",
                 "|------|----------|-----------|-------|"]
        for key in METRICS:
            lines.append(f"| {key} | {out['baseline_metrics'].get(key)} | "
                         f"{out['candidate_metrics'].get(key)} | {out['metric_delta'].get(key)} |")
        lines.append("")
        _write(args.out_md, "\n".join(lines))
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if not out["regressed_cases"] else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="intent-v2 独立评分")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--split", choices=("dev", "holdout"), required=True)
    p.add_argument("--runs-dir", required=True)
    p.add_argument("--independence", default="")
    p.add_argument("--human-scorecard", default="")
    p.add_argument("--judge-cmd", default="")
    p.add_argument("--calibration", default="")
    p.add_argument("--config", default="")
    p.add_argument("--out-json", default="")
    p.add_argument("--out-md", default="")
    p.set_defaults(fn=cmd_score)
    p = sub.add_parser("compare")
    p.add_argument("--baseline", required=True)
    p.add_argument("--candidate", required=True)
    p.add_argument("--out-json", default="")
    p.add_argument("--out-md", default="")
    p.set_defaults(fn=cmd_compare)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
