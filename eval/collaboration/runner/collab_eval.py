#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单 Agent / 多 Agent 对照实验：结构校验与汇总。

用法：
    python3 eval/collaboration/runner/collab_eval.py check --file eval/collaboration/results.json
    python3 eval/collaboration/runner/collab_eval.py compare --file eval/collaboration/results.json
    python3 eval/collaboration/runner/collab_eval.py selftest

纪律：
- 样本不足 / 条件不可比 ⇒ 只能标为探索性，不做强结论；
- `status=not_evaluated` 时输出 NOT EVALUATED（退出码 2），不得写成"多 Agent 有收益"；
- 指标字段见 docs/ext/multi-agent-tasks.md §6。

退出码：0 = 已评估并有可比较数据；1 = FAIL；2 = NOT EVALUATED / 参数错误。
"""

from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

METRICS = [
    ("completion_s", "完成时间(s)", "lower"),
    ("tokens", "token", "lower"),
    ("cost_usd", "成本(USD)", "lower"),
    ("rework_rounds", "返工轮数", "lower"),
    ("valid_defects", "有效缺陷/遗漏", "higher"),
    ("false_positives", "误报", "lower"),
    ("unsupported_expansions", "无依据扩展", "lower"),
    ("file_conflicts", "文件冲突数", "lower"),
    ("review_findings", "评审发现数", "lower"),
    ("review_fixed", "评审修复数", "higher"),
]
MODE = {"single", "multi"}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def validate(data):
    problems = []
    if data.get("version") != 1:
        problems.append("version 必须为 1")
    if data.get("status") not in {"evaluated", "not_evaluated", "exploratory"}:
        problems.append("status 越域")
    if data.get("status") == "not_evaluated" and not data.get("reason"):
        problems.append("not_evaluated 必须有 reason")
    cond = data.get("conditions") or {}
    for key in ("same_inputs", "same_model", "same_acceptance"):
        if key not in cond:
            problems.append(f"conditions 缺 {key}")
    groups = data.get("groups") or []
    if data.get("status") != "not_evaluated" and len(groups) < 3:
        problems.append(f"至少需要 3 组任务类型；当前 {len(groups)}")
    for gi, group in enumerate(groups):
        gid = group.get("group_id") or f"#{gi}"
        if not group.get("task_type"):
            problems.append(f"{gid}: 缺 task_type")
        if not group.get("input_hash"):
            problems.append(f"{gid}: 缺 input_hash（可比性证据）")
        runs = group.get("runs") or []
        modes = {r.get("mode") for r in runs}
        if modes != MODE:
            problems.append(f"{gid}: 需同时包含 single 与 multi 运行（当前 {sorted(modes)}）")
        for ri, run in enumerate(runs):
            rid = f"{gid}/run{ri}"
            if run.get("mode") not in MODE:
                problems.append(f"{rid}: mode 越域")
            if not run.get("model"):
                problems.append(f"{rid}: 缺 model")
            for key, label, _dir in METRICS:
                if not isinstance(run.get(key), (int, float)) and key not in ("tokens", "cost_usd"):
                    problems.append(f"{rid}: {key} 缺失/非数值")
            if run.get("tests_passed") not in (True, False):
                problems.append(f"{rid}: tests_passed 必须是布尔")
    return problems


def summarize(data):
    rows = []
    for group in data.get("groups") or []:
        gid = group.get("group_id")
        for mode in ("single", "multi"):
            runs = [r for r in group.get("runs", []) if r.get("mode") == mode]
            if not runs:
                continue
            row = {"group_id": gid, "task_type": group.get("task_type"), "mode": mode,
                   "repeats": len(runs)}
            for key, label, _dir in METRICS:
                vals = [r[key] for r in runs if isinstance(r.get(key), (int, float))]
                row[key] = round(sum(vals) / len(vals), 2) if vals else None
            row["tests_pass_rate"] = round(
                sum(1 for r in runs if r.get("tests_passed")) / len(runs), 2)
            rows.append(row)
    return rows


def compare(rows):
    out = []
    by_group = {}
    for row in rows:
        by_group.setdefault(row["group_id"], {})[row["mode"]] = row
    for gid, pair in by_group.items():
        if set(pair) != MODE:
            out.append({"group_id": gid, "status": "NOT EVALUATED", "reason": "缺 single 或 multi"})
            continue
        delta = {}
        for key, label, direction in METRICS:
            a, b = pair["single"].get(key), pair["multi"].get(key)
            if a is None or b is None:
                delta[key] = None
                continue
            raw = round(b - a, 2)
            better = (raw < 0) if direction == "lower" else (raw > 0)
            delta[key] = {"single": a, "multi": b, "delta": raw, "multi_better": better}
        out.append({"group_id": gid, "status": "exploratory"
                    if min(pair["single"]["repeats"], pair["multi"]["repeats"]) < 2 else "evaluated",
                    "delta": delta})
    return out


def cmd_check(path):
    data = load(path)
    problems = validate(data)
    if problems:
        print("FAIL: 对照实验记录结构")
        for p in problems:
            print(f"  - {p}")
        return 1
    if data.get("status") == "not_evaluated":
        print(f"NOT EVALUATED: {data.get('reason')}")
        print("  只有 harness 与字段；不得写成多 Agent 有稳定收益。")
        return 2
    print(f"PASS: 对照实验记录结构（{len(data.get('groups', []))} 组）")
    return 0


def cmd_compare(path, as_json=False):
    data = load(path)
    problems = validate(data)
    if problems:
        print("FAIL: 对照实验记录结构", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    rows = summarize(data)
    if not rows:
        print("NOT EVALUATED: 无运行记录")
        return 2
    compared = compare(rows)
    if as_json:
        print(json.dumps({"rows": rows, "comparison": compared,
                          "isolation": data.get("isolation", "degraded")},
                         ensure_ascii=False, indent=2))
    else:
        print(f"{'group':<6} {'mode':<7} {'repeats':<8} {'完成s':<8} {'token':<8} "
              f"{'返工':<6} {'缺陷':<6} {'误报':<6} {'冲突':<6} {'测试通过率':<10}")
        for r in rows:
            print(f"{r['group_id']:<6} {r['mode']:<7} {r['repeats']:<8} "
                  f"{str(r.get('completion_s')):<8} {str(r.get('tokens')):<8} "
                  f"{str(r.get('rework_rounds')):<6} {str(r.get('valid_defects')):<6} "
                  f"{str(r.get('false_positives')):<6} {str(r.get('file_conflicts')):<6} "
                  f"{r.get('tests_pass_rate')}")
        for c in compared:
            if c.get("status") == "NOT EVALUATED":
                print(f"{c['group_id']}: NOT EVALUATED（{c['reason']}）")
            else:
                better = [k for k, v in c["delta"].items()
                          if v and v["delta"] != 0 and v["multi_better"]]
                worse = [k for k, v in c["delta"].items()
                         if v and v["delta"] != 0 and not v["multi_better"]]
                equal = [k for k, v in c["delta"].items() if v and v["delta"] == 0]
                print(f"{c['group_id']}: {c['status']}；multi 更优 {better}；更差 {worse}；持平 {equal}")
        print("隔离级别：" + str(data.get("isolation", "degraded")))
    if any(c.get("status") == "NOT EVALUATED" for c in compared):
        print("RESULT=NOT EVALUATED（存在缺少 single/multi 的组，不得计入通过）")
        return 2
    return 0


def selftest():
    ok = True
    complete = {
        "version": 1, "status": "exploratory", "isolation": "degraded",
        "conditions": {"same_inputs": True, "same_model": True, "same_acceptance": True},
        "groups": [
            {"group_id": "G1", "task_type": "bugfix", "input_hash": "abc123",
             "runs": [
                 dict(mode="single", model="m", completion_s=10, tokens=100, cost_usd=0.1,
                      rework_rounds=2, valid_defects=1, false_positives=2,
                      unsupported_expansions=1, file_conflicts=0, tests_passed=True,
                      review_findings=2, review_fixed=1),
                 dict(mode="multi", model="m", completion_s=8, tokens=120, cost_usd=0.12,
                      rework_rounds=1, valid_defects=2, false_positives=1,
                      unsupported_expansions=0, file_conflicts=0, tests_passed=True,
                      review_findings=3, review_fixed=3),
             ]},
            {"group_id": "G2", "task_type": "feature", "input_hash": "def456",
             "runs": [
                 dict(mode="single", model="m", completion_s=20, tokens=200, cost_usd=0.2,
                      rework_rounds=1, valid_defects=2, false_positives=0,
                      unsupported_expansions=0, file_conflicts=1, tests_passed=True,
                      review_findings=2, review_fixed=2),
                 dict(mode="multi", model="m", completion_s=25, tokens=260, cost_usd=0.26,
                      rework_rounds=2, valid_defects=2, false_positives=0,
                      unsupported_expansions=0, file_conflicts=2, tests_passed=False,
                      review_findings=2, review_fixed=2),
             ]},
            {"group_id": "G3", "task_type": "docs", "input_hash": "ghi789",
             "runs": [
                 dict(mode="single", model="m", completion_s=5, tokens=50, cost_usd=0.05,
                      rework_rounds=0, valid_defects=0, false_positives=0,
                      unsupported_expansions=0, file_conflicts=0, tests_passed=True,
                      review_findings=1, review_fixed=1),
                 dict(mode="multi", model="m", completion_s=6, tokens=70, cost_usd=0.07,
                      rework_rounds=0, valid_defects=0, false_positives=0,
                      unsupported_expansions=0, file_conflicts=0, tests_passed=True,
                      review_findings=1, review_fixed=1),
             ]},
        ],
    }
    problems = validate(complete)
    ok = ok and not problems
    print(("✅" if not problems else "❌") + f" 完整 3 组记录通过结构校验（{problems}）")
    rows = summarize(complete)
    compared = compare(rows)
    ok = ok and len(rows) == 6 and len(compared) == 3
    print(("✅" if len(rows) == 6 and len(compared) == 3 else "❌")
          + f" 汇总 6 行 / 3 组比较（实际 {len(rows)} / {len(compared)}）")
    g1 = next(c for c in compared if c["group_id"] == "G1")
    ok = ok and g1["delta"]["completion_s"]["multi_better"]
    print(("✅" if g1["delta"]["completion_s"]["multi_better"] else "❌")
          + " G1 完成时间 multi 更优")
    ok = ok and not g1["delta"]["review_findings"]["multi_better"]
    print(("✅" if not g1["delta"]["review_findings"]["multi_better"] else "❌")
          + " G1 评审发现更多不应算更优")
    missing = dict(complete, groups=complete["groups"][:2])
    problems = validate(missing)
    ok = ok and any("至少需要 3 组" in p for p in problems)
    print(("✅" if any("至少需要 3 组" in p for p in problems) else "❌")
          + " 少于 3 组被拒绝")
    ne = dict(complete, status="not_evaluated", reason="未运行", groups=[])
    problems = validate(ne)
    ok = ok and not problems
    print(("✅" if not problems else "❌") + " not_evaluated + reason 合法")
    print("collab_eval selftest:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="单/多 Agent 对照实验")
    sub = ap.add_subparsers(dest="cmd", required=True)
    default = os.path.join(ROOT, "eval", "collaboration", "results.json")
    p = sub.add_parser("check")
    p.add_argument("--file", default=default)
    p = sub.add_parser("compare")
    p.add_argument("--file", default=default)
    p.add_argument("--json", action="store_true")
    sub.add_parser("selftest")
    args = ap.parse_args(argv)
    if args.cmd == "selftest":
        return selftest()
    if args.cmd == "check":
        return cmd_check(args.file)
    return cmd_compare(args.file, args.json)


if __name__ == "__main__":
    sys.exit(main())
