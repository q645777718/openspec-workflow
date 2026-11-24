#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立模型盲测执行器：只把输入喂给外部模型命令，不读取答案键/评分卡。

用法：
    INTENT_MODEL_CMD='my-model --stdin' INTENT_MODEL_NAME='model-x' \
      python3 eval/intent/runner/run_blind.py --suite holdout
    python3 eval/intent/runner/run_blind.py --suite holdout --dry-run

行为：
- 从 `eval/intent/holdout/`（或 `blind/`）读取输入；**不读取 answer-key**；
- 每个案例把提示词通过 stdin 传给 `INTENT_MODEL_CMD`，输出写 `runs/<suite>/<case>.md`；
- 写 `manifest.json`（model / prompt_sha256 / revision / generated_at）；
- 未设置模型命令 ⇒ 输出 NOT EVALUATED + 复现命令，退出 2；不伪造运行结果。

退出码：0 已生成 runs；1 FAIL；2 NOT EVALUATED / 参数错误。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
EVAL = os.path.join(ROOT, "eval", "intent")
SUITES = {
    "holdout": os.path.join(EVAL, "holdout"),
    "blind": os.path.join(EVAL, "blind"),
}

GENERIC = (
    "执行 grill-with-docs Step 0 Intent Pre-Pass：输出 bucket、1-3 行摘要、"
    "以及若要追问时唯一一个问题（含推荐答案）。\n"
    "先判断是否命中资产/索引类、阶段产物类、异步事件/批量长任务类信号；"
    "命中时先查仓库事实，再只问会改变正确性/可复现性/升级/维护的决策。\n"
    "风险、未决决策、fatal 分开；N/A 必须带仓库证据；追问只问最关键的一项。\n"
)


def cases(suite):
    base = SUITES[suite]
    out = {}
    for fn in sorted(os.listdir(base)):
        if fn.endswith(".md"):
            with open(os.path.join(base, fn), encoding="utf-8") as fh:
                out[fn[:-3]] = fh.read()
    return out


def prompt(text):
    return GENERIC + "\n【输入】\n" + text.strip() + "\n"


def sh(cmd):
    return hashlib.sha256(cmd.encode("utf-8")).hexdigest()[:12]


def main(argv=None):
    ap = argparse.ArgumentParser(description="独立盲测执行器")
    ap.add_argument("--suite", choices=sorted(SUITES), default="holdout")
    ap.add_argument("--runs-dir", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    cmd = os.environ.get("INTENT_MODEL_CMD")
    model = os.environ.get("INTENT_MODEL_NAME") or (f"cmd-sha:{sh(cmd)}" if cmd else "")
    runs_dir = args.runs_dir or os.path.join(EVAL, "runs", args.suite)
    all_cases = cases(args.suite)
    if not all_cases:
        print(f"FAIL: suite {args.suite} 无输入", file=sys.stderr)
        return 1
    if not cmd:
        print("NOT EVALUATED: 未设置 INTENT_MODEL_CMD（没有模型调用条件）")
        print("复现命令：")
        print(f"  INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \\")
        print(f"    python3 eval/intent/runner/run_blind.py --suite {args.suite}")
        print("说明：数据集完整性 ≠ 模型通过；未运行前不得写通过率。")
        return 2
    if args.dry_run:
        for cid, text in all_cases.items():
            print(f"===== {cid} =====")
            print(prompt(text))
        print(f"DRY-RUN: 将写入 {runs_dir}/<case>.md 与 manifest.json")
        return 0

    os.makedirs(runs_dir, exist_ok=True)
    try:
        revision = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                                  capture_output=True, text=True).stdout.strip() or "nogit"
    except Exception:
        revision = "nogit"
    manifest = {}
    for cid, text in all_cases.items():
        p = prompt(text)
        proc = subprocess.run(cmd, shell=True, input=p, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"FAIL: {cid} 模型命令退出 {proc.returncode}", file=sys.stderr)
            return 1
        with open(os.path.join(runs_dir, f"{cid}.md"), "w", encoding="utf-8") as fh:
            fh.write(proc.stdout)
        manifest[cid] = {
            "model": model,
            "prompt_sha256": hashlib.sha256(p.encode("utf-8")).hexdigest(),
            "revision": revision,
            "generated_at": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
    with open(os.path.join(runs_dir, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"PASS: 已生成 {len(manifest)} 条 runs → {runs_dir}")
    print("下一步：由独立评审填写 scorecard；未评分前不得声称通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
