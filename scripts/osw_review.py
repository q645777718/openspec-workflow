#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw review —— 冷评审协议（S2）

把「评审」做成**可替换的进程契约**，而不是某家模型的私有行为：

    stdin  ← 评审包 JSON（只含 DoD + diff；无开发叙事、无会话历史）
    stdout → 评审结论 JSON
    stderr → 诊断（不参与判定）

    {
      "verdict": "pass" | "return",
      "blocking": [{"id": "R1", "why": "…", "evidence": "path/to/file.py:42"}],
      "notes": ["…"]
    }

三条硬约束（对应验收 A1/A2/A3）：

1. **零继承（A1）**：每次评审是**新进程**，`HOME`/`TMPDIR` 重定向，
   `CLINE_*` / `OPENSPEC_*` / `ANTHROPIC_*` 等会话与凭据变量一律剔除 ——
   新 agent 不继承原 agent 的任何上下文。
2. **输入白名单（A1）**：评审包只由 ``plan.md``（DoD）+ ``git diff`` 组成；
   ``design.md`` / ``review.md`` / 会话历史**不会**进入模型。
3. **结论可核（A2/A3）**：``evidence`` 必须是 **改动集内** 的 ``path:line``；
   编造路径、pass 与 return 自相矛盾、响应不是 JSON —— 一律判协议违规。

模型策略：**同模型、不同 agent 实例**（新进程即新 agent）。要更强可换家族，
只需换 ``--reviewer-cmd``。

用法::

    # 生成评审包（调试/人工评审）
    python3 scripts/osw_review.py packet --change openspec/changes/<name> --out /tmp/packet.json

    # 用任意可执行体做评审（读 stdin，写 stdout）
    python3 scripts/osw_review.py check --change openspec/changes/<name> \
        --reviewer-cmd "node runtime/cline/reviewer.mjs"

退出码：``0`` = 评审通过；``1`` = 评审退回或协议违规。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import subprocess
import sys
from pathlib import Path

REVIEW_SCHEMA = "osw.review.v1"
MAX_DIFF = 120_000


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_packet(change: Path, diff_text: str, *, max_diff: int = MAX_DIFF) -> dict:
    """只允许 DoD + diff 进入评审包（防污染的核心）。"""
    plan_path = change / "plan.md"
    dod = plan_path.read_text(encoding="utf-8") if plan_path.is_file() else ""
    truncated = len(diff_text) > max_diff
    return {
        "schema": REVIEW_SCHEMA,
        "dod": dod,
        "diff": diff_text[:max_diff],
        "diff_truncated": truncated,
        "dod_present": bool(dod.strip()),
    }


def changed_paths(diff_text: str) -> set[str]:
    """从统一 diff 提取改动文件集合（用于证据路径核验）。"""
    paths: set[str] = set()
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            paths.add(line[6:].strip())
        elif line.startswith("--- a/"):
            paths.add(line[6:].strip())
    return {p for p in paths if p and p != "/dev/null"}


def validate_response(raw: str, allowed_paths: set[str]) -> tuple[dict | None, list[str]]:
    """校验评审响应；返回（响应对象, 问题列表）。问题非空即协议违规。"""
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError as exc:
        return None, [f"响应不是合法 JSON：{exc}"]
    if not isinstance(obj, dict):
        return None, ["响应必须是 JSON 对象"]

    problems: list[str] = []
    verdict = obj.get("verdict")
    if verdict not in ("pass", "return"):
        problems.append(f"verdict 非法：{verdict!r}（允许 pass / return）")

    blocking = obj.get("blocking", [])
    if not isinstance(blocking, list):
        problems.append("blocking 必须是数组")
        blocking = []

    for idx, item in enumerate(blocking):
        if not isinstance(item, dict):
            problems.append(f"blocking[{idx}] 必须是对象")
            continue
        for key in ("id", "why", "evidence"):
            if not str(item.get(key, "")).strip():
                problems.append(f"blocking[{idx}] 缺字段 {key}")
        evidence = str(item.get("evidence", ""))
        if evidence:
            path = evidence.split(":")[0].strip()
            if path not in allowed_paths:
                problems.append(f"blocking[{idx}] 证据不在改动集内：{path!r}（疑似编造）")

    if verdict == "pass" and blocking:
        problems.append("自相矛盾：verdict=pass 但存在阻断项")
    if verdict == "return" and not blocking:
        problems.append("自相矛盾：verdict=return 但未给阻断项")
    return obj, problems


def run_reviewer(
    cmd: list[str], packet: dict, *, cwd: Path, env: dict, timeout: int = 600
) -> subprocess.CompletedProcess:
    """以**新进程**执行评审（stdin 评审包，stdout 结论）。"""
    return subprocess.run(
        cmd,
        input=json.dumps(packet, ensure_ascii=False),
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def review(
    change: Path, *, cmd: str, sandbox: Path, env: dict, diff_text: str, timeout: int = 600
) -> dict:
    """执行一次冷评审，返回可并入 verdict 的 check 记录。"""
    packet = build_packet(change, diff_text)
    argv = shlex.split(cmd)
    proc = run_reviewer(argv, packet, cwd=sandbox, env=env, timeout=timeout)
    obj, problems = validate_response(proc.stdout or "", changed_paths(diff_text))

    if proc.returncode != 0 and not problems:
        problems.append(f"评审进程退出码 {proc.returncode}")
    if obj is not None and obj.get("verdict") == "return" and not problems:
        problems = [f"退回：{b.get('why', '')}" for b in obj.get("blocking", [])]

    status = "pass" if not problems else "fail"
    return {
        "id": "review",
        "name": "冷评审",
        "status": status,
        "cmd": cmd,
        "rc": proc.returncode,
        "out_sha256": sha256_text(proc.stdout or ""),
        "duration_ms": 0,
        "detail": problems or [f"verdict={obj.get('verdict') if obj else '?'}"],
        "packet_sha256": sha256_text(json.dumps(packet, ensure_ascii=False, sort_keys=True)),
        "diff_truncated": packet["diff_truncated"],
        "dod_present": packet["dod_present"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw review", description="冷评审协议")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_packet = sub.add_parser("packet", help="生成评审包")
    p_packet.add_argument("--change", required=True)
    p_packet.add_argument("--diff", default="", help="补丁文件；省略则用 git diff HEAD")
    p_packet.add_argument("--out", default="")
    p_packet.add_argument("--repo", default="", help="仓库根；省略则用本脚本所在仓库")

    p_check = sub.add_parser("check", help="执行一次冷评审")
    p_check.add_argument("--change", required=True)
    p_check.add_argument("--reviewer-cmd", required=True)
    p_check.add_argument("--diff", default="")
    p_check.add_argument("--repo", default="")
    p_check.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    change = Path(args.change).resolve()
    repo = Path(args.repo).resolve() if args.repo else Path(__file__).resolve().parents[1]

    if args.diff:
        diff_text = Path(args.diff).read_text(encoding="utf-8")
    else:
        proc = subprocess.run(
            ["git", "-C", str(repo), "diff", "HEAD", "--binary"],
            capture_output=True,
            text=True,
        )
        diff_text = proc.stdout

    if args.cmd == "packet":
        packet = build_packet(change, diff_text)
        text = json.dumps(packet, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).write_text(text + "\n", encoding="utf-8")
            print(f"packet → {args.out}（dod_present={packet['dod_present']}, "
                  f"diff_truncated={packet['diff_truncated']}）")
        else:
            print(text)
        return 0

    # 与 osw_verify 一致的进程隔离
    import tempfile

    import osw_verify as O

    with tempfile.TemporaryDirectory(prefix="osw-review-home-") as home:
        env, stripped = O.clean_env(Path(home))
        result = review(
            change, cmd=args.reviewer_cmd, sandbox=repo, env=env, diff_text=diff_text
        )
    result["stripped_env"] = stripped

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        mark = "✅" if result["status"] == "pass" else "❌"
        print(f"{mark} review = {result['status']}  (rc={result['rc']})")
        for line in result["detail"]:
            print(f"   {line[:160]}")
        print(f"   packet_sha256 = {result['packet_sha256'][:16]}")
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
