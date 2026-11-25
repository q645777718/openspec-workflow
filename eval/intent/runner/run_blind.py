#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立模型盲测执行器：只把输入喂给外部模型命令/端点，不读取答案键/评分卡。

v1（历史盲测）：
    INTENT_MODEL_CMD='my-model --stdin' INTENT_MODEL_NAME='model-x' \
      python3 eval/intent/runner/run_blind.py --suite holdout

v2（intent-v2 数据集）：
    INTENT_MODEL_CMD='my-model --stdin' INTENT_MODEL_NAME='model-x' \
      python3 eval/intent/runner/run_blind.py \
        --dataset-dir eval/intent/datasets/intent-v2 --split holdout

    # 或外部 HTTP 端点（POST {"prompt": ...}，返回 {"output": ...} 或纯文本）
    INTENT_MODEL_ENDPOINT='http://127.0.0.1:8000/generate' INTENT_MODEL_NAME='model-x' \
      python3 eval/intent/runner/run_blind.py \
        --dataset-dir eval/intent/datasets/intent-v2 --split holdout

行为：
- 只读取输入与 prompt；**从不读取 labels.json / answer-key / scorecard**；
- 每个案例写 `runs/<...>/<case>.md`，并写 manifest（模型、prompt 版本/哈希、
  revision、数据集输入 hash、逐案例状态、耗时、退出码）；
- 未设置模型命令/端点 ⇒ 输出 NOT EVALUATED + 复现命令，退出 2；
- 空输出/命令失败逐案例记录，**不静默排除**；存在空/失败 ⇒ 退出 1。

退出码：0 所有案例有输出；1 至少一个案例空/失败；2 NOT EVALUATED / 参数错误。
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
EVAL = os.path.join(ROOT, "eval", "intent")
SUITES = {
    "holdout": os.path.join(EVAL, "holdout"),
    "blind": os.path.join(EVAL, "blind"),
}
DEFAULT_DATASET = os.path.join(EVAL, "datasets", "intent-v2")
DEFAULT_PROMPT = os.path.join(EVAL, "prompts", "intent-preflight-v2.md")

GENERIC_V1 = (
    "执行 grill-with-docs Step 0 Intent Pre-Pass：输出 bucket、1-3 行摘要、"
    "以及若要追问时唯一一个问题（含推荐答案）。\n"
    "先判断是否命中资产/索引类、阶段产物类、异步事件/批量长任务类信号；"
    "命中时先查仓库事实，再只问会改变正确性/可复现性/升级/维护的决策。\n"
    "风险、未决决策、fatal 分开；N/A 必须带仓库证据；追问只问最关键的一项。\n"
)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intent_dataset as DS  # noqa: E402


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_text(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def cases_v1(suite: str) -> dict[str, str]:
    base = SUITES[suite]
    out = {}
    for fn in sorted(os.listdir(base)):
        if fn.endswith(".md"):
            out[fn[:-3]] = read_text(os.path.join(base, fn))
    return out


def prompt_v1(text: str) -> str:
    return GENERIC_V1 + "\n【输入】\n" + text.strip() + "\n"


def prompt_v2(prompt_text: str, text: str) -> str:
    return prompt_text.rstrip() + "\n\n" + text.strip() + "\n"


def revision() -> str:
    try:
        out = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        return out or "nogit"
    except Exception:
        return "nogit"


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def call_model(cmd: str | None, endpoint: str | None, prompt: str,
               timeout: int) -> tuple[int, str, str]:
    """Return (exit_code, stdout, stderr). Exactly one of cmd/endpoint is set."""
    if cmd:
        proc = subprocess.run(cmd, shell=True, input=prompt, capture_output=True,
                              text=True, timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr
    data = json.dumps({"prompt": prompt}).encode("utf-8")
    req = urllib.request.Request(endpoint, data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            ctype = (resp.headers.get("Content-Type") or "").lower()
    except urllib.error.HTTPError as exc:
        return 1, "", f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:2000]}"
    except Exception as exc:  # noqa: BLE001 - report, never fake output
        return 1, "", f"{type(exc).__name__}: {exc}"
    if "application/json" in ctype:
        try:
            payload = json.loads(body)
            if isinstance(payload, dict):
                for key in ("output", "text", "content", "response"):
                    if isinstance(payload.get(key), str):
                        return 0, payload[key], ""
                return 1, "", f"JSON 响应缺 output/text/content/response：{body[:500]}"
        except json.JSONDecodeError:
            return 1, "", f"声称 JSON 但无法解析：{body[:500]}"
    return 0, body, ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="独立盲测执行器（v1 / intent-v2）")
    ap.add_argument("--suite", choices=sorted(SUITES), default="holdout")
    ap.add_argument("--dataset-dir", default="")
    ap.add_argument("--split", choices=("dev", "holdout"), default="")
    ap.add_argument("--prompt-file", default="")
    ap.add_argument("--prompt-version", default="")
    ap.add_argument("--runs-dir", default="")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    v2 = bool(args.dataset_dir)
    if v2 and not args.split:
        print("FAIL: --dataset-dir 需要同时给 --split dev|holdout", file=sys.stderr)
        return 2
    if v2:
        dataset_dir = os.path.abspath(args.dataset_dir)
        all_cases = DS.load_inputs(dataset_dir, args.split)
        manifest = DS.load_manifest(dataset_dir)
        prompt_path = os.path.abspath(args.prompt_file or DEFAULT_PROMPT)
        if not os.path.isfile(prompt_path):
            print(f"FAIL: 缺 prompt 文件 {prompt_path}", file=sys.stderr)
            return 2
        prompt_text = read_text(prompt_path)
        prompt_version = args.prompt_version or "v2"
        runs_dir = args.runs_dir or os.path.join(
            EVAL, "runs", manifest.get("dataset_version", "intent-v2"), args.split)
        dataset_label = manifest.get("dataset_version", "intent-v2")
        inputs_sha = DS.aggregate_inputs_hash(all_cases)
    else:
        all_cases = cases_v1(args.suite)
        prompt_text = GENERIC_V1
        prompt_version = args.prompt_version or "v1"
        runs_dir = args.runs_dir or os.path.join(EVAL, "runs", args.suite)
        dataset_label = args.suite
        inputs_sha = sha256_text("\n".join(cases_v1(args.suite).values()))

    if not all_cases:
        print(f"FAIL: 数据集无输入（{dataset_label}/{args.split or args.suite}）", file=sys.stderr)
        return 1

    cmd = os.environ.get("INTENT_MODEL_CMD")
    endpoint = os.environ.get("INTENT_MODEL_ENDPOINT")
    if cmd and endpoint:
        print("FAIL: INTENT_MODEL_CMD 与 INTENT_MODEL_ENDPOINT 只能设置一个", file=sys.stderr)
        return 2
    model = os.environ.get("INTENT_MODEL_NAME") or (
        f"cmd-sha:{sha256_text(cmd)[:12]}" if cmd else
        (f"endpoint:{endpoint}" if endpoint else ""))
    if not cmd and not endpoint and not args.dry_run:
        print("NOT EVALUATED: 未设置 INTENT_MODEL_CMD 或 INTENT_MODEL_ENDPOINT（没有模型调用条件）")
        print("复现命令：")
        if v2:
            print(f"  INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \\")
            print(f"    python3 eval/intent/runner/run_blind.py --dataset-dir {args.dataset_dir} --split {args.split}")
        else:
            print("  INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \\")
            print(f"    python3 eval/intent/runner/run_blind.py --suite {args.suite}")
        print("说明：数据集完整性 ≠ 模型通过；未运行前不得写通过率。")
        return 2

    prompts = {}
    for cid, text in all_cases.items():
        prompts[cid] = (prompt_v2(prompt_text, text) if v2 else prompt_v1(text))

    if args.dry_run:
        for cid in all_cases:
            print(f"===== {cid} =====")
            print(prompts[cid])
        print(f"DRY-RUN: 将写入 {runs_dir}/<case>.md 与 manifest.json")
        return 0

    os.makedirs(runs_dir, exist_ok=True)
    rev = revision()
    per_case = {}
    any_problem = False
    for cid in sorted(all_cases):
        prompt = prompts[cid]
        started = time.time()
        try:
            code, out, err = call_model(cmd, endpoint, prompt, args.timeout)
            timed_out = False
        except subprocess.TimeoutExpired as exc:
            code, out, err, timed_out = 124, "", f"timeout after {args.timeout}s: {exc}", True
        duration_ms = int((time.time() - started) * 1000)
        out = out or ""
        status = "ok"
        if code != 0:
            status = "error"
        elif not out.strip():
            status = "empty"
        if status != "ok":
            any_problem = True
        out_path = os.path.join(runs_dir, f"{cid}.md")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(out)
        per_case[cid] = {
            "model": model,
            "prompt_version": prompt_version,
            "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "revision": rev,
            "status": status,
            "output_sha256": sha256_text(out),
            "duration_ms": duration_ms,
            "exit_code": code,
            "timed_out": timed_out,
            "generated_at": now_iso(),
        }
        if err:
            per_case[cid]["stderr_tail"] = err[-2000:]

    meta = {
        "dataset": dataset_label,
        "split": args.split if v2 else args.suite,
        "model": model,
        "prompt_version": prompt_version,
        "prompt_sha256": hashlib.sha256(prompt_text.encode("utf-8")).hexdigest(),
        "revision": rev,
        "generated_at": now_iso(),
        "inputs_sha256": inputs_sha,
        "case_count": len(all_cases),
        "ok_count": sum(1 for c in per_case.values() if c["status"] == "ok"),
        "empty_count": sum(1 for c in per_case.values() if c["status"] == "empty"),
        "error_count": sum(1 for c in per_case.values() if c["status"] == "error"),
        "isolation": {
            "model_receives_labels": False,
            "runner_reads_labels": False,
            "note": "run_blind.py uses intent_dataset.load_inputs only; labels are scorer-only",
        },
    }
    manifest_path = os.path.join(runs_dir, "manifest.json")
    if v2:
        payload = {"_meta": meta, "cases": per_case}
    else:
        # 保持 v1 扁平形状，intent_eval.py 仍可读取；额外字段被忽略。
        payload = dict(per_case)
        payload["_meta"] = meta
    with open(manifest_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    print(f"{'PASS' if not any_problem else 'FAIL'}: 已生成 {len(per_case)} 条 runs → {runs_dir}")
    print(f"  ok={meta['ok_count']} empty={meta['empty_count']} error={meta['error_count']}")
    print("下一步：由独立评分步骤（intent_score.py / 人工评分卡）评分；未评分前不得声称通过。")
    return 0 if not any_problem else 1


if __name__ == "__main__":
    sys.exit(main())
