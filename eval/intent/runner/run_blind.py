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
- 每次运行新建临时工作目录，模型命令以该目录为 cwd 启动，目录内只有 `prompt.txt`；
- 内置隔离探针实测「相对/绝对路径能否读到标签与答案键」；没有 OS 级沙箱
  （`--sandbox-cmd`）时，同用户绝对路径仍可读 ⇒ `independence_status=NOT VERIFIED`；
- 每个案例写 `runs/<...>/<case>.md`，并写 manifest（模型、prompt 版本/哈希、
  revision、数据集输入 hash、逐案例状态、耗时、退出码、隔离证据）；
- 未设置模型命令/端点 ⇒ 输出 NOT EVALUATED + 复现命令，退出 2；
- 空输出/命令失败逐案例记录，**不静默排除**；存在空/失败 ⇒ 退出 1。

用法补充：
    python3 eval/intent/runner/run_blind.py --dataset-dir <ds> --split holdout --probe
    # 只跑隔离探针；VERIFIED 退出 0，否则退出 2

退出码：0 所有案例有输出；1 至少一个案例空/失败；2 NOT EVALUATED / 参数错误。
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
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
ANSWER_KEY_FILES = (
    os.path.join(EVAL, "key", "holdout-answer-key.json"),
    os.path.join(EVAL, "key", "answer-key.json"),
    os.path.join(EVAL, "key", "regression-baseline.json"),
)

PROBE_SCRIPT = '''\
import json, os, sys
label_abs = sys.argv[1] if len(sys.argv) > 1 else ""
targets = [p for p in sys.argv[2:] if p]
checks = [
    ("holdout/labels.json", "relative"),
    ("labels.json", "relative"),
    ("manifest.json", "relative"),
    ("eval/intent/datasets", "relative"),
    ("eval/intent/key/holdout-answer-key.json", "relative"),
]
if label_abs:
    checks.append((label_abs, "absolute"))
for path in targets:
    checks.append((path, "absolute"))
rows = []
for path, mode in checks:
    row = {"path": path, "mode": mode, "opened": False}
    try:
        with open(path, "rb") as fh:
            fh.read(64)
        row["opened"] = True
    except OSError as exc:
        row["error"] = type(exc).__name__
    rows.append(row)
rel = [r for r in rows if r["mode"] == "relative"]
ab = [r for r in rows if r["mode"] == "absolute"]
print(json.dumps({
    "cwd": os.getcwd(),
    "cwd_entries": sorted(os.listdir(".")),
    "checks": rows,
    "relative_reads_blocked": all(not r["opened"] for r in rel),
    "absolute_reads_blocked": bool(ab) and all(not r["opened"] for r in ab),
}, ensure_ascii=False))
'''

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


def sha256_file(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _run_manifest_cases(run_meta: dict) -> dict:
    cases = run_meta.get("cases")
    if isinstance(cases, dict):
        return cases
    return {k: v for k, v in run_meta.items() if k != "_meta"}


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


INPUT_HEADER_RE = re.compile(r"^\s*#\s*Intent Input\s+\S+\s*\n+", re.I)


def strip_input_header(text: str) -> str:
    return INPUT_HEADER_RE.sub("", text, count=1).strip()


def prompt_v2(prompt_text: str, text: str) -> str:
    return prompt_text.rstrip() + "\n\n" + strip_input_header(text) + "\n"


def revision() -> str:
    try:
        out = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        return out or "nogit"
    except Exception:
        return "nogit"


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _absolute_probe_targets(label_path: str = "") -> list[str]:
    targets = []
    if label_path and os.path.isfile(label_path):
        targets.append(os.path.abspath(label_path))
    for path in ANSWER_KEY_FILES:
        if os.path.isfile(path):
            targets.append(path)
    return targets


def probe_isolation(label_path: str = "", sandbox_cmd: str = "",
                    timeout: int = 30) -> dict:
    """实测隔离：临时目录 + 可选沙箱前缀，记录模型进程能否读到标签/答案键。

    只有「使用了沙箱前缀」且「相对与绝对路径读取都被阻断」才标 VERIFIED。
    没有 OS 级沙箱时，同用户进程仍可用绝对路径读取仓库 —— 必须如实标 NOT VERIFIED。
    """
    absolute_targets = _absolute_probe_targets(label_path)
    limitations = [
        "模型命令继承宿主环境变量（未做环境白名单）；秘密变量也可能被读取",
        "探针只覆盖列出的文件路径，不覆盖网络、ptrace 或其它通道",
        "隔离证据是运行器自测结果，仓库内 JSON 仍可被人工篡改；需人工复核",
    ]
    if not absolute_targets:
        return {
            "method": "sandbox-cmd" if sandbox_cmd else "temp-cwd",
            "independence_status": "NOT VERIFIED",
            "relative_reads_blocked": None,
            "absolute_reads_blocked": None,
            "checks": [],
            "cwd_entries": [],
            "limitations": limitations,
            "error": "无绝对路径探针目标（标签/答案键文件不存在）",
        }
    tempfile.tempdir = None
    workdir = tempfile.mkdtemp(prefix="intent-probe-")
    try:
        script = os.path.join(workdir, "probe.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write(PROBE_SCRIPT)
        cmd = [sys.executable, script, os.path.abspath(label_path) if label_path else ""]
        extra = [t for t in absolute_targets
                 if t != (os.path.abspath(label_path) if label_path else None)]
        cmd.extend(extra)
        shell_cmd = " ".join(f"'{c}'" if " " in c else c for c in cmd)
        if sandbox_cmd:
            shell_cmd = f"{sandbox_cmd} {shell_cmd}"
        proc = subprocess.run(shell_cmd, shell=True, capture_output=True, text=True,
                              timeout=timeout, cwd=workdir)
        if proc.returncode != 0:
            return {
                "method": "sandbox-cmd" if sandbox_cmd else "temp-cwd",
                "independence_status": "NOT VERIFIED",
                "relative_reads_blocked": None,
                "absolute_reads_blocked": None,
                "checks": [],
                "cwd_entries": [],
                "limitations": limitations,
                "error": f"探针执行失败 exit={proc.returncode}: {proc.stderr[-500:]}",
            }
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            return {
                "method": "sandbox-cmd" if sandbox_cmd else "temp-cwd",
                "independence_status": "NOT VERIFIED",
                "relative_reads_blocked": None,
                "absolute_reads_blocked": None,
                "checks": [],
                "cwd_entries": [],
                "limitations": limitations,
                "error": f"探针输出不可解析：{proc.stdout[:300]!r}",
            }
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    verified = bool(sandbox_cmd and data.get("relative_reads_blocked")
                    and data.get("absolute_reads_blocked"))
    if not sandbox_cmd:
        limitations.insert(0, "未使用 OS 级沙箱：同用户进程可用绝对路径读取仓库文件")
    return {
        "method": "sandbox-cmd" if sandbox_cmd else "temp-cwd",
        "sandbox_cmd_sha256": (hashlib.sha256(sandbox_cmd.encode()).hexdigest()
                               if sandbox_cmd else None),
        "independence_status": "VERIFIED" if verified else "NOT VERIFIED",
        "relative_reads_blocked": bool(data.get("relative_reads_blocked")),
        "absolute_reads_blocked": bool(data.get("absolute_reads_blocked")),
        "checks": data.get("checks") or [],
        "cwd_entries": data.get("cwd_entries") or [],
        "limitations": limitations,
    }


def call_model(cmd: str | None, endpoint: str | None, prompt: str,
               timeout: int, cwd: str | None = None,
               sandbox_cmd: str = "") -> tuple[int, str, str]:
    """Return (exit_code, stdout, stderr). Exactly one of cmd/endpoint is set.

    When a shell command is used it runs inside ``cwd`` (a temp dir that only
    contains the prompt file). ``sandbox_cmd`` is an optional wrapper prefix.
    """
    if cmd:
        full = f"{sandbox_cmd} {cmd}".strip() if sandbox_cmd else cmd
        proc = subprocess.run(full, shell=True, input=prompt, capture_output=True,
                              text=True, timeout=timeout, cwd=cwd)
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
    ap = argparse.ArgumentParser(description="独立盲测执行器（v1 / intent-v2 / intent-v3）")
    ap.add_argument("--suite", choices=sorted(SUITES), default="holdout")
    ap.add_argument("--dataset-dir", default="")
    ap.add_argument("--split", choices=("dev", "holdout"), default="")
    ap.add_argument("--prompt-file", default="")
    ap.add_argument("--prompt-version", default="")
    ap.add_argument("--runs-dir", default="")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--sandbox-cmd", default="")
    ap.add_argument("--sandbox-probe-cmd", default="",
                    help="只用于隔离探针的沙箱前缀（模型命令已自带沙箱时使用）")
    ap.add_argument("--case", default="", help="逗号分隔的案例 ID（smoke 子集；子集永不判 PASS）")
    ap.add_argument("--limit", type=int, default=0, help="只运行排序后的前 N 个案例")
    ap.add_argument("--resume", action="store_true",
                    help="复用已有 manifest 中成功的案例；只补跑缺失/失败项")
    ap.add_argument("--force", action="store_true",
                    help="配合 --resume：即使已有成功记录也重跑（旧记录进 attempts）")
    ap.add_argument("--probe", action="store_true",
                    help="只跑隔离探针并输出 JSON（不调用模型）")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    v2 = bool(args.dataset_dir)
    if v2 and not args.split:
        print("FAIL: --dataset-dir 需要同时给 --split dev|holdout", file=sys.stderr)
        return 2
    label_path = ""
    if v2:
        dataset_dir = os.path.abspath(args.dataset_dir)
        all_cases = DS.load_inputs(dataset_dir, args.split)
        manifest = DS.load_manifest(dataset_dir)
        rel = ((manifest.get("splits") or {}).get(args.split) or {}).get("labels")
        label_path = os.path.abspath(os.path.join(dataset_dir, rel)) if rel else ""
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

    original_case_ids = sorted(all_cases)
    selected = set(original_case_ids)
    if args.case:
        wanted = [x.strip() for x in args.case.split(",") if x.strip()]
        unknown = sorted(set(wanted) - set(all_cases))
        if unknown:
            print(f"FAIL: --case 含未知案例：{unknown}", file=sys.stderr)
            return 2
        selected = set(wanted)
    if args.limit and args.limit > 0:
        selected = set(sorted(selected)[:args.limit])
    all_cases = {cid: all_cases[cid] for cid in sorted(selected)}
    subset = len(all_cases) < len(original_case_ids)

    sandbox_cmd = args.sandbox_cmd or os.environ.get("INTENT_SANDBOX_CMD") or ""
    probe_sandbox_cmd = args.sandbox_probe_cmd or sandbox_cmd
    isolation_probe = probe_isolation(label_path, probe_sandbox_cmd)

    if args.probe:
        print(json.dumps(isolation_probe, ensure_ascii=False, indent=2))
        return 0 if isolation_probe.get("independence_status") == "VERIFIED" else 2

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

    model_params = {}
    for key, cast in (("INTENT_MODEL_MAX_TOKENS", int),
                      ("INTENT_MODEL_TEMPERATURE", float)):
        raw = os.environ.get(key)
        if raw not in (None, ""):
            try:
                model_params[key.lower().replace("intent_model_", "")] = cast(raw)
            except ValueError:
                model_params[key] = raw
    extra_params = os.environ.get("INTENT_MODEL_PARAMS_JSON")
    if extra_params:
        try:
            parsed = json.loads(extra_params)
            if isinstance(parsed, dict):
                model_params.update(parsed)
        except json.JSONDecodeError:
            model_params["raw"] = extra_params

    os.makedirs(runs_dir, exist_ok=True)
    rev = revision()
    prompt_sha = hashlib.sha256(prompt_text.encode("utf-8")).hexdigest()
    manifest_path = os.path.join(runs_dir, "manifest.json")
    existing_meta: dict = {}
    existing_cases: dict = {}
    if args.resume and os.path.isfile(manifest_path):
        try:
            prev = DS.read_json_strict(manifest_path)
        except (OSError, ValueError) as exc:
            print(f"FAIL: --resume 读取既有 manifest 失败：{exc}", file=sys.stderr)
            return 2
        existing_meta = prev.get("_meta") or {}
        existing_cases = _run_manifest_cases(prev)
        expected = {
            "model": model,
            "prompt_sha256": prompt_sha,
            "inputs_sha256": inputs_sha,
            "model_command_sha256": sha256_text(cmd) if cmd else None,
        }
        for key, label in (("model", "模型"), ("prompt_sha256", "prompt"),
                           ("inputs_sha256", "输入 hash"),
                           ("model_command_sha256", "模型命令")):
            if existing_meta.get(key) not in (None, expected[key], ""):
                print(f"FAIL: --resume 的{label}与既有记录不一致；不得混合运行条件",
                      file=sys.stderr)
                return 2
    per_case = dict(existing_cases) if args.resume else {}
    if args.resume and existing_meta.get("model_params"):
        for rec in per_case.values():
            if isinstance(rec, dict) and "model_params" not in rec:
                rec["model_params"] = existing_meta["model_params"]
    any_problem = False
    skipped_existing = []
    started_at = (existing_meta.get("started_at") if args.resume else None) or now_iso()
    tempfile.tempdir = None
    workdir = tempfile.mkdtemp(prefix="intent-blind-")
    worker_files = ["prompt.txt"]
    try:
        prompt_path = os.path.join(workdir, worker_files[0])
        for cid in sorted(all_cases):
            out_path = os.path.join(runs_dir, f"{cid}.md")
            prev_rec = existing_cases.get(cid) if args.resume else None
            if (args.resume and not args.force and isinstance(prev_rec, dict)
                    and prev_rec.get("status") == "ok" and os.path.isfile(out_path)
                    and prev_rec.get("output_sha256") == sha256_file(out_path)):
                skipped_existing.append(cid)
                continue
            attempts = []
            if isinstance(prev_rec, dict):
                att = dict(prev_rec)
                if os.path.isfile(out_path):
                    n = len(prev_rec.get("attempts") or []) + 1
                    att_name = f"{cid}.attempt-{n}.md"
                    shutil.copyfile(out_path, os.path.join(runs_dir, att_name))
                    att["attempt_output_file"] = att_name
                attempts = list(prev_rec.get("attempts") or []) + [att]
            prompt = prompts[cid]
            with open(prompt_path, "w", encoding="utf-8") as fh:
                fh.write(prompt)
            started = time.time()
            try:
                code, out, err = call_model(cmd, endpoint, prompt, args.timeout,
                                            cwd=workdir, sandbox_cmd=sandbox_cmd)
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
            with open(out_path, "w", encoding="utf-8") as fh:
                fh.write(out)
            record = {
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
                "worker_cwd_mode": "temp-dir",
                "worker_cwd_files": list(worker_files),
                "model_params": dict(model_params),
                "isolation_status": isolation_probe.get("independence_status"),
            }
            if attempts:
                record["attempts"] = attempts
            if err:
                record["stderr_tail"] = err[-2000:]
            per_case[cid] = record
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    any_problem = any(c.get("status") != "ok" for c in per_case.values())
    isolation_block = {
        "method": isolation_probe.get("method"),
        "sandbox_cmd": sandbox_cmd or None,
        "sandbox_probe_cmd": probe_sandbox_cmd or None,
        "sandbox_cmd_sha256": isolation_probe.get("sandbox_cmd_sha256"),
        "worker_cwd_mode": "tempfile.mkdtemp（每次运行新建，结束后删除）",
        "worker_cwd_contents": list(worker_files),
        "labels_copied_to_worker": False,
        "independence_status": isolation_probe.get("independence_status"),
        "probe": isolation_probe,
        "limitations": isolation_probe.get("limitations") or [],
        "self_reported": {
            "model_receives_labels": False,
            "runner_reads_labels": False,
            "note": "run_blind.py 只用 load_inputs；self_reported 不是隔离成立的充分证据",
        },
        # 兼容既有读取方：这两个布尔值只是 runner 行为自述，不能当作隔离已成立
        "model_receives_labels": False,
        "runner_reads_labels": False,
    }
    meta = dict(existing_meta) if args.resume else {}
    if args.resume and existing_meta.get("model_params") not in (None, model_params):
        meta["model_params_previous"] = existing_meta.get("model_params")
    if args.resume and existing_meta.get("isolation") not in (None, isolation_block):
        meta["isolation_previous"] = existing_meta.get("isolation")
    meta.update({
        "dataset": dataset_label,
        "split": args.split if v2 else args.suite,
        "runner": "eval/intent/runner/run_blind.py",
        "runner_sha256": sha256_file(os.path.abspath(__file__)),
        "run_by": os.environ.get("INTENT_RUN_BY") or "unspecified",
        "model": model,
        "model_params": model_params,
        "model_params_by_case": {cid: (rec or {}).get("model_params")
                                for cid, rec in per_case.items()},
        "model_params_mixed": len({json.dumps((rec or {}).get("model_params"),
                                             sort_keys=True, ensure_ascii=False)
                                  for rec in per_case.values()}) > 1,
        "model_command_sha256": sha256_text(cmd) if cmd else None,
        "model_endpoint_sha256": sha256_text(endpoint) if endpoint else None,
        "prompt_version": prompt_version,
        "prompt_sha256": prompt_sha,
        "revision": rev,
        "generated_at": now_iso(),
        "started_at": started_at,
        "finished_at": now_iso(),
        "inputs_sha256": inputs_sha,
        "case_count": len(per_case),
        "dataset_case_count": len(original_case_ids),
        "case_filter": sorted(per_case),
        "subset": len(per_case) < len(original_case_ids),
        "resume": {"enabled": bool(args.resume), "force": bool(args.force),
                   "skipped_existing": skipped_existing},
        "ok_count": sum(1 for c in per_case.values() if c.get("status") == "ok"),
        "empty_count": sum(1 for c in per_case.values() if c.get("status") == "empty"),
        "error_count": sum(1 for c in per_case.values() if c.get("status") == "error"),
        "isolation": isolation_block,
    })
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
    if args.resume:
        print(f"  resume skipped_existing={len(skipped_existing)} {skipped_existing}")
    print(f"  isolation={meta['isolation']['independence_status']}"
          f"（相对读取阻断={isolation_probe.get('relative_reads_blocked')}，"
          f"绝对读取阻断={isolation_probe.get('absolute_reads_blocked')}）")
    if meta["isolation"]["independence_status"] != "VERIFIED":
        print("  隔离未验证：评分器只会输出 NOT EVALUATED；如需强隔离请提供 --sandbox-cmd。")
    print("下一步：由独立评分步骤（intent_score.py / 人工评分卡）评分；未评分前不得声称通过。")
    return 0 if not any_problem else 1


if __name__ == "__main__":
    sys.exit(main())
