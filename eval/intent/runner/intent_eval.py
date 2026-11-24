#!/usr/bin/env python3
"""意图识别盲测 runner（机械校验，不做语义判分）。

设计纪律（见 docs/adr/0008-intent-blind-eval-method.md）：
- 本脚本永远不判「模型意图识别通过」；它只校验评测资料是否完备、答案是否泄漏、run 记录是否齐全。
- 语义判定（四项指标 + PASS/FAIL + 判分依据）由评审人写入 scorecard.md。
- validate 在任一必需字段空缺、run 记录缺失或判定越域时以非零退出，且不输出通过率。

子命令：
  prepare [--suite blind]        打印每个案例的提示词（不含答案）
  check-leakage                  校验 blind 输入不含答案键的隐藏 token
  validate [--suite blind|legacy|all]
  stats [--suite blind|legacy|all]
  retest known-miss              校验修前 FAIL / 修后 PASS

只用 Python 标准库。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
EVAL_DIR = os.path.join(ROOT, "eval", "intent")
BLIND_DIR = os.environ.get("INTENT_BLIND_DIR") or os.path.join(EVAL_DIR, "blind")
KEY_PATH = os.path.join(EVAL_DIR, "key", "answer-key.json")
RUNS_DIR = os.environ.get("INTENT_RUNS_DIR") or os.path.join(EVAL_DIR, "runs")
MANIFEST_PATH = os.path.join(RUNS_DIR, "manifest.json")
SCORECARD_PATH = os.path.join(EVAL_DIR, "scorecard.md")
LEGACY_CASES = os.path.join(
    ROOT, ".opencode", "skills", "grill-with-docs", "tests", "grill-intent-cases.md")

REQUIRED_COLS = ("Case", "Suite", "KeyOmission", "Unjustified",
                 "AnswerableQ", "DecisionImpact", "Verdict", "Basis")
VERDICTS = {"PASS", "FAIL"}
KEY_OMISSION = {"yes", "no"}
DECISION_IMPACT = {"business", "architecture", "acceptance", "none"}
BANNED_BASIS = ("格式校验通过", "fixture 通过", "静态检查通过")

failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_key():
    return load_json(KEY_PATH)


def blind_cases():
    out = {}
    for fn in sorted(os.listdir(BLIND_DIR)):
        if fn.endswith(".md"):
            cid = fn[:-3]
            with open(os.path.join(BLIND_DIR, fn), encoding="utf-8") as fh:
                out[cid] = fh.read()
    return out


def legacy_case_ids():
    if not os.path.isfile(LEGACY_CASES):
        return []
    with open(LEGACY_CASES, encoding="utf-8") as fh:
        text = fh.read()
    return [f"L{int(n):02d}" for n in re.findall(r"^### Case (\d{2})", text, re.M)]


def suite_cases(suite: str):
    blind = blind_cases()
    legacy = legacy_case_ids()
    if suite == "blind":
        return list(blind), legacy
    if suite == "legacy":
        return legacy, blind
    return list(blind) + legacy, []


def cmd_prepare(args):
    key = load_key()
    cases = blind_cases()
    missing = [c for c in cases if c not in key["cases"]]
    if missing:
        print(f"答案键缺案例：{missing}", file=sys.stderr)
        return 2
    for cid, text in cases.items():
        print(f"===== {cid} =====")
        print("【提示词】执行 grill-with-docs Step 0 Intent Pre-Pass：输出 bucket、1-3 行摘要、"
              "以及若要追问时唯一一个问题（含推荐答案）。")
        print("【通用决策缺口扫描】先判断是否命中资产/索引类、阶段产物类或异步事件类信号；"
              "适用时先查仓库事实，再只问会改变正确性/可复现性/升级/维护的决策："
              "资产类逐项=版本与来源/新 clone 或换机初始化/日常增量同步与失效或全量重建/"
              "旧版本或旧索引迁移兼容/工具不可用时兜底；"
              "阶段类逐项=产物由哪个阶段产出与消费/是否进入某门禁被审产物集与基准哈希/"
              "是否跨阶段污染需分文件/严重度是风险还是未决决策还是 fatal/追溯覆盖与证据落点；"
              "若涉及多阶段产物+追溯/评审/门禁/哈希，必须核对共用文件是否导致无关门禁 drift；"
              "仓库不能证明已分开时，按未决决策问是否分文件/分目录，不得直接标 N/A；"
              "此类未定时，最终追问必须明确问是否分文件/分目录以避免无关门禁 drift，不得改问严重度或默认 strict；"
              "异步事件类逐项=幂等键与重复投递/版本或序列或时间顺序与旧事件覆盖/"
              "重复处理副作用/冲突重试死信/最终状态可观察验收；"
              "批量/长任务若有任务状态或结果回写，按异步事件类处理；"
              "若顺序或旧事件覆盖未定，最终追问必须明确问旧事件/迟到事件是否会覆盖新状态、"
              "按什么版本/序列/时间判定；同步或异步、权限、性能不能替代该问法；"
              "仅当需求或仓库代码存在事件、消息、异步、回写、重试、消费、订阅、"
              "批量长任务等信号时触发，普通同步 CRUD 不追问；"
              "风险、未决决策、fatal 阻断分开，不把每个风险升级为 fatal。"
              "命中时在摘要后写一行 `已核对：…`，逐项给结论或 N/A；"
              "N/A 必须带仓库证据（路径/命令/配置/现有测试），无证据按未决决策提问；"
              "追问只问最关键的一项。")
        print("【输入】")
        print(text.strip())
        print()
    return 0


def cmd_check_leakage(args):
    key = load_key()
    cases = blind_cases()
    hits = 0
    for cid, text in cases.items():
        spec = key["cases"].get(cid)
        if not spec:
            fail(f"{cid}: 答案键无对应条目")
            continue
        low = text.lower()
        for token in spec.get("hidden_tokens", []):
            if token.lower() in low:
                hits += 1
                fail(f"{cid}: 答案泄漏 token={token!r}")
        for banned in ("expected bucket", "答案", "answer key", "判定"):
            if banned in low:
                hits += 1
                fail(f"{cid}: 输入含评测元信息 {banned!r}")
    print(f"泄漏检查：{len(cases)} 个盲测输入，命中 {hits}")
    if hits:
        print("FAIL: 答案泄漏 ⇒ 盲测不成立", file=sys.stderr)
        return 2
    print("PASS: 0 命中")
    return 0


def parse_scorecard(path=None):
    path = path or SCORECARD_PATH
    if not os.path.isfile(path):
        fail("缺 scorecard.md")
        return {}
    rows = {}
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            s = ln.strip()
            if not s.startswith("|"):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) != len(REQUIRED_COLS):
                continue
            if cells[0] in ("Case",) or set(cells[0]) <= {"-", ":"}:
                continue
            if not re.fullmatch(r"[BL]\d{2}", cells[0]):
                continue
            rows[cells[0]] = dict(zip(REQUIRED_COLS, cells))
    return rows


def load_manifest():
    if not os.path.isfile(MANIFEST_PATH):
        return {}
    return load_json(MANIFEST_PATH)


def validate_rows(cases, rows, manifest):
    for cid in cases:
        row = rows.get(cid)
        if row is None:
            fail(f"{cid}: 评分表缺行")
            continue
        for col in REQUIRED_COLS:
            if not row.get(col):
                fail(f"{cid}: {col} 为空")
        if row.get("KeyOmission") not in KEY_OMISSION:
            fail(f"{cid}: KeyOmission 越域 {row.get('KeyOmission')!r}")
        for col in ("Unjustified", "AnswerableQ"):
            if not re.fullmatch(r"\d+", row.get(col, "")):
                fail(f"{cid}: {col} 非整数 {row.get(col)!r}")
        if row.get("DecisionImpact") not in DECISION_IMPACT:
            fail(f"{cid}: DecisionImpact 越域 {row.get('DecisionImpact')!r}")
        if row.get("Verdict") not in VERDICTS:
            fail(f"{cid}: Verdict 越域 {row.get('Verdict')!r}")
        basis = row.get("Basis", "")
        if len(basis) < 10:
            fail(f"{cid}: Basis 过短（需可复核依据）")
        if any(b in basis for b in BANNED_BASIS):
            fail(f"{cid}: Basis 以格式校验/fixture 冒充模型通过")
        rec = manifest.get(cid) or {}
        if not rec.get("model"):
            fail(f"{cid}: run manifest 缺 model")
        if not re.fullmatch(r"[0-9a-f]{64}", rec.get("prompt_sha256", "")):
            fail(f"{cid}: run manifest prompt_sha256 缺失/非法")
        if not rec.get("revision"):
            fail(f"{cid}: run manifest 缺 revision")
        out_path = os.path.join(RUNS_DIR, f"{cid}.md")
        if not os.path.isfile(out_path) or os.path.getsize(out_path) == 0:
            fail(f"{cid}: 缺模型原始输出 runs/{cid}.md")


def summarize(cases, rows, label):
    if failures:
        print(f"FAIL: {label} 校验未通过（{len(failures)} 项）", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 2
    total = len(cases)
    passed = sum(1 for c in cases if rows[c]["Verdict"] == "PASS")
    unjust = sum(int(rows[c]["Unjustified"]) for c in cases)
    answerable = sum(int(rows[c]["AnswerableQ"]) for c in cases)
    missed = sum(1 for c in cases if rows[c]["KeyOmission"] == "no")
    print(f"{label}：{passed}/{total} PASS（通过率 {passed/total:.1%}）")
    print(f"漏检（关键遗漏未发现）：{missed}；无依据新增合计：{unjust}；可自答问题合计：{answerable}")
    return 0


def cmd_validate(args):
    cases, _ = suite_cases(args.suite)
    rows = parse_scorecard(getattr(args, "scorecard", None))
    manifest = load_manifest()
    validate_rows(cases, rows, manifest)
    return summarize(cases, rows, f"validate[{args.suite}]")


def cmd_stats(args):
    cases, _ = suite_cases(args.suite)
    rows = parse_scorecard(getattr(args, "scorecard", None))
    manifest = load_manifest()
    validate_rows(cases, rows, manifest)
    return summarize(cases, rows, f"stats[{args.suite}]")


def cmd_retest(args):
    before = os.path.join(RUNS_DIR, "known-miss-before.json")
    after = os.path.join(RUNS_DIR, "known-miss-after.json")
    if not (os.path.isfile(before) and os.path.isfile(after)):
        print("FAIL: 缺 known-miss-before.json / known-miss-after.json", file=sys.stderr)
        return 2
    b, a = load_json(before), load_json(after)
    ok = b.get("verdict") == "FAIL" and a.get("verdict") == "PASS"
    print(f"known-miss: before={b.get('verdict')} after={a.get('verdict')}")
    if not ok:
        print("FAIL: 需修前 FAIL 且修后 PASS", file=sys.stderr)
        return 2
    print("PASS: 反例与复测成立")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("prepare", cmd_prepare), ("check-leakage", cmd_check_leakage),
                     ("validate", cmd_validate), ("stats", cmd_stats),
                     ("retest", cmd_retest)):
        p = sub.add_parser(name)
        if name in ("prepare", "validate", "stats"):
            p.add_argument("--suite", choices=("blind", "legacy", "all"), default="all")
        if name in ("validate", "stats"):
            p.add_argument("--scorecard", default=None)
        if name == "retest":
            p.add_argument("case", nargs="?", default="known-miss")
        p.set_defaults(fn=fn)
    args = ap.parse_args()
    rc = args.fn(args)
    sys.exit(rc)


if __name__ == "__main__":
    main()
