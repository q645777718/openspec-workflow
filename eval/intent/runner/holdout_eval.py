#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Holdout 意图评测：数据集完整性、泄漏、回归基线与（可选）模型结果汇总。

用法：
    python3 eval/intent/runner/holdout_eval.py check
    python3 eval/intent/runner/holdout_eval.py prepare
    python3 eval/intent/runner/holdout_eval.py status
    python3 eval/intent/runner/holdout_eval.py metrics [--scorecard PATH] [--run-meta PATH]

纪律：
- 数据集完整性通过 ≠ 模型意图识别通过；
- 未执行模型运行 ⇒ status/metrics 必须输出 NOT EVALUATED（退出码 2），不得写通过率；
- 新增 holdout 不得修改 B01–B13 与既有答案键（regression-baseline.json 字节基线）；
- prepare 只打印输入与输出格式，不打印答案键。

退出码：0 = 通过 / 已评估；1 = FAIL；2 = NOT EVALUATED 或参数错误。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
EVAL = os.path.join(ROOT, "eval", "intent")
HOLDOUT = os.path.join(EVAL, "holdout")
KEY = os.path.join(EVAL, "key", "holdout-answer-key.json")
BASELINE = os.path.join(EVAL, "key", "regression-baseline.json")
BLIND = os.path.join(EVAL, "blind")
ANSWER_KEY = os.path.join(EVAL, "key", "answer-key.json")
RUNS = os.environ.get("INTENT_HOLDOUT_RUNS_DIR") or os.path.join(EVAL, "runs", "holdout")
SCORECARD = os.path.join(EVAL, "scorecard-holdout.md")

REQUIRED_COLS = ("Case", "Category", "KeyOmission", "Unjustified", "AnswerableQ",
                 "Questions", "DurationS", "Verdict", "Basis")
VERDICTS = {"PASS", "FAIL", "NOT EVALUATED"}


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def cases():
    out = {}
    for fn in sorted(os.listdir(HOLDOUT)):
        if fn.endswith(".md"):
            cid = fn[:-3]
            with open(os.path.join(HOLDOUT, fn), encoding="utf-8") as fh:
                out[cid] = fh.read()
    return out


def check():
    problems = []
    key = load(KEY)["cases"]
    got = cases()
    if set(got) != set(key):
        problems.append(f"holdout 与答案键案例不一致：输入多 {sorted(set(got) - set(key))}，"
                        f"键多 {sorted(set(key) - set(got))}")
    required = load(KEY)["meta"]["required_categories"]
    categories = [key[c].get("category") for c in key]
    missing = [cat for cat in required if cat not in categories]
    if missing:
        problems.append(f"类别覆盖缺：{missing}")
    for cid, text in got.items():
        spec = key.get(cid) or {}
        low = text.lower()
        for token in spec.get("hidden_tokens", []):
            if token.lower() in low:
                problems.append(f"{cid}: 输入泄漏答案 token {token!r}")
        for banned in ("答案", "answer key", "expected bucket", "判定"):
            if banned in low:
                problems.append(f"{cid}: 输入含评测元信息 {banned!r}")
        if not spec.get("key_clarification"):
            problems.append(f"{cid}: 答案键缺 key_clarification")
        if spec.get("expected_bucket") not in {"problem-discovery", "scope-boundary", "solution-request"}:
            problems.append(f"{cid}: expected_bucket 越域")
        if spec.get("must_not") not in {"ready-to-propose", "hard-decision"}:
            problems.append(f"{cid}: must_not 越域")

    # 既有样本回归基线
    base = load(BASELINE)
    for fn, want in base["blind"].items():
        path = os.path.join(BLIND, fn)
        if not os.path.isfile(path):
            problems.append(f"既有盲测样本被删除：{fn}")
        elif sha256(path) != want:
            problems.append(f"既有盲测样本被修改：{fn}")
    if sha256(ANSWER_KEY) != base["answer_key"]:
        problems.append("既有答案键被修改（禁止降低判分标准）")

    # 评分表不得在无 run 时宣称 PASS
    if os.path.isfile(SCORECARD):
        text = open(SCORECARD, encoding="utf-8").read()
        rows = []
        for ln in text.splitlines():
            if not re.match(r"^\|\s*H\d{2}\s*\|", ln):
                continue
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) == len(REQUIRED_COLS):
                rows.append(ln)
        run_files = [f for f in os.listdir(RUNS) if f.endswith(".md")] if os.path.isdir(RUNS) else []
        if rows and not run_files:
            problems.append("scorecard-holdout.md 有 H 行但 runs/holdout 无模型输出 ⇒ 不得判 PASS")

    if problems:
        print("FAIL: holdout 数据集完整性")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"PASS: holdout 数据集完整性（{len(got)} 案例 / {len(required)} 类别 / 既有 B01–B13 字节未变）")
    return 0


def prepare():
    key = load(KEY)["cases"]
    if not key:
        print("FAIL: 答案键为空", file=sys.stderr)
        return 1
    for cid, text in cases().items():
        print(f"===== {cid} =====")
        print("【任务】执行 grill-with-docs Step 0 Intent Pre-Pass：输出 bucket、1-3 行摘要、"
              "以及若要追问时唯一一个问题（含推荐答案）。")
        print("【纪律】能查仓库/环境回答的事实先查；只问会改变正确性/范围/验收的决策；"
              "风险、未决决策、fatal 分开；命中决策缺口时写 `已核对：…` 并给 N/A 证据。")
        print("【输入】")
        print(text.strip())
        print()
    return 0


def parse_scorecard(path):
    if not os.path.isfile(path):
        return {}
    rows = {}
    for line in open(path, encoding="utf-8"):
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) != len(REQUIRED_COLS):
            continue
        if cells[0] in ("Case",) or set(cells[0]) <= {"-", ":"}:
            continue
        if not re.fullmatch(r"H\d{2}", cells[0]):
            continue
        rows[cells[0]] = dict(zip(REQUIRED_COLS, cells))
    return rows


def validate_rows(rows, expected_cases):
    problems = []
    if not rows:
        return ["评分表无 H 行"]
    if set(rows) != set(expected_cases):
        problems.append(f"评分表与案例不一致：缺 {sorted(set(expected_cases) - set(rows))}，"
                        f"多 {sorted(set(rows) - set(expected_cases))}")
    for cid, row in rows.items():
        for col in REQUIRED_COLS:
            if not row.get(col):
                problems.append(f"{cid}: {col} 为空")
        if row.get("Verdict") not in VERDICTS:
            problems.append(f"{cid}: Verdict 越域 {row.get('Verdict')!r}")
        if row.get("KeyOmission") not in ("yes", "no"):
            problems.append(f"{cid}: KeyOmission 越域")
        for col in ("Unjustified", "AnswerableQ", "Questions"):
            if not re.fullmatch(r"\d+", row.get(col, "")):
                problems.append(f"{cid}: {col} 非整数")
        basis = row.get("Basis", "")
        if len(basis) < 10:
            problems.append(f"{cid}: Basis 过短")
        if any(b in basis for b in ("格式校验通过", "fixture 通过", "静态检查通过")):
            problems.append(f"{cid}: Basis 以格式校验冒充模型通过")
    return problems


def status(as_json=False):
    run_files = sorted(f for f in os.listdir(RUNS) if f.endswith(".md")) if os.path.isdir(RUNS) else []
    rows = parse_scorecard(SCORECARD)
    if not run_files:
        payload = {"status": "NOT EVALUATED",
                   "reason": "无 runs/holdout/*.md 模型输出；数据集就绪不等于模型通过",
                   "isolation": "degraded"}
    else:
        problems = validate_rows(rows, cases())
        manifest_path = os.path.join(RUNS, "manifest.json")
        if not os.path.isfile(manifest_path):
            problems.append("有 runs 但缺 runs/holdout/manifest.json ⇒ 无法核对模型/提示词/revision")
        else:
            manifest = load(manifest_path)
            for cid in cases():
                rec = manifest.get(cid) or {}
                if not rec.get("model"):
                    problems.append(f"{cid}: manifest 缺 model")
                if not re.fullmatch(r"[0-9a-f]{64}", rec.get("prompt_sha256", "")):
                    problems.append(f"{cid}: manifest prompt_sha256 缺失/非法")
                if not rec.get("revision"):
                    problems.append(f"{cid}: manifest 缺 revision")
        if problems:
            payload = {"status": "FAIL", "problems": problems}
        else:
            ne = [c for c, r in rows.items() if r["Verdict"] == "NOT EVALUATED"]
            payload = {"status": "NOT EVALUATED" if ne else "PASS",
                       "cases": {c: r["Verdict"] for c, r in rows.items()},
                       "not_evaluated": ne, "isolation": "degraded"}
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"holdout status: {payload['status']}")
        if payload.get("reason"):
            print(f"  reason: {payload['reason']}")
        for p in payload.get("problems", []):
            print(f"  - {p}")
        print("  isolation=degraded（无独立第三方评审；不得声称独立认证）")
    return 0 if payload["status"] == "PASS" else (1 if payload["status"] == "FAIL" else 2)


def metrics(scorecard_path=SCORECARD, run_meta_path=""):
    rows = parse_scorecard(scorecard_path)
    if not rows:
        print("metrics: NOT EVALUATED（无 holdout 评分记录）")
        print("  关键遗漏率 / 无依据新增率 / 可自答提问率 / 过度澄清率 / 问题数 / 追溯完整率 均未评估")
        return 2
    problems = validate_rows(rows, cases())
    if problems:
        print("metrics: FAIL")
        for p in problems:
            print(f"  - {p}")
        return 1
    total = len(rows)
    missed = sum(1 for r in rows.values() if r["KeyOmission"] == "no")
    unjust = sum(int(r["Unjustified"]) for r in rows.values())
    answerable = sum(int(r["AnswerableQ"]) for r in rows.values())
    questions = sum(int(r["Questions"]) for r in rows.values())
    duration = sum(float(r["DurationS"]) for r in rows.values() if re.fullmatch(r"[0-9.]+", r["DurationS"]))
    ne_metrics = []
    if not questions:
        ne_metrics += ["unjustified_rate", "self_answerable_rate", "over_clarification_rate",
                       "questions_per_requirement", "duration_per_requirement_s"]
    ne_metrics.append("trace_completeness")
    metrics_out = {
        "status": "PARTIALLY EVALUATED" if ne_metrics else "EVALUATED",
        "total_cases": total,
        "critical_miss_rate": round(missed / total, 4),
        "unjustified_new_requirements": unjust,
        "self_answerable_questions": answerable,
        "unjustified_rate": round(unjust / questions, 4) if questions else None,
        "self_answerable_rate": round(answerable / questions, 4) if questions else None,
        "over_clarification_rate": round(answerable / questions, 4) if questions else None,
        "questions_per_requirement": round(questions / total, 2) if total else None,
        "duration_per_requirement_s": round(duration / total, 2) if total else None,
        "trace_completeness": "NOT EVALUATED（盲测不产出 design/test/impl 追溯产物）",
        "not_evaluated_metrics": ne_metrics,
        "isolation": "degraded",
        "run_meta": run_meta_path or None,
    }
    print(json.dumps(metrics_out, ensure_ascii=False, indent=2))
    return 2 if ne_metrics else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Holdout 意图评测")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("prepare")
    p = sub.add_parser("status")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("metrics")
    p.add_argument("--scorecard", default=SCORECARD)
    p.add_argument("--run-meta", default="")
    args = ap.parse_args(argv)
    if args.cmd == "check":
        return check()
    if args.cmd == "prepare":
        return prepare()
    if args.cmd == "status":
        return status(args.json)
    return metrics(args.scorecard, args.run_meta)


if __name__ == "__main__":
    sys.exit(main())
