#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CI 检查入口：统一区分 PASS / FAIL / SKIP / NOT EVALUATED。

用法：
    python3 scripts/ci_check.py [--config .openspec-ci.json] [--json] [--list]
    python3 scripts/ci_check.py --config templates/ci-config.json

纪律：
- NOT EVALUATED 与 SKIP 不得转成 PASS；
- `--allow-not-evaluated`（配置 not_evaluated_policy.allowed）只表示"可接受的未评估"，
  摘要仍保留 NOT EVALUATED；
- 退出码：0 = 全部必需项 PASS（允许项可 NOT EVALUATED）；1 = 任一必需项 FAIL；
  2 = 无 FAIL 但必需项存在 NOT EVALUATED / SKIP。

不自动发布、不自动合并、不推送远端。
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ext_common as C  # noqa: E402

PASS, FAIL, SKIP, NE = C.PASS, C.FAIL, C.SKIP, C.NOT_EVALUATED
WORKFLOW_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_TEST_COMMANDS = {
    "python": "python3 -m unittest discover -s tests -p 'test_*.py'",
    "java": "mvn -B -q test",
    "node": "npm test",
}


def default_config():
    return {
        "version": 1,
        "project": {"language": "python", "test_commands": [], "strict": True},
        "checks": [
            {"id": "verify-all", "kind": "verify", "arg": "all", "required": True},
            {"id": "verify-selftest", "kind": "verify", "arg": "selftest", "required": True},
            {"id": "workflow-unit-tests", "kind": "command",
             "command": "python3 -m unittest discover -s tests -p 'test_*.py'", "required": True},
            {"id": "ext-selftests", "kind": "command",
             "command": "python3 scripts/ext_selftest.py", "required": True},
            {"id": "java-kafka", "kind": "command", "command": "bash scripts/java-kafka-local.sh",
             "required": False, "requires": ["mvn", "java"],
             "not_evaluated_reason": "缺少 mvn/java 时不评估；不得计为 PASS"},
        ],
        "not_evaluated_policy": {"allowed": ["java-kafka"], "note": "允许未评估但不得记为 PASS"},
    }


def load_config(path):
    if not path:
        return default_config()
    if not os.path.isfile(path):
        raise SystemExit(f"配置不存在：{path}")
    cfg = C.load_json(path)
    cfg.setdefault("project", {"language": "python", "test_commands": [], "strict": True})
    cfg.setdefault("checks", [])
    cfg.setdefault("not_evaluated_policy", {"allowed": []})
    return cfg


def run(cmd, cwd=None, timeout=1800):
    started = time.time()
    try:
        proc = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True,
                              timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr, round(time.time() - started, 2)
    except subprocess.TimeoutExpired as exc:
        return 124, exc.stdout or "", f"TIMEOUT after {timeout}s", round(time.time() - started, 2)


def tail_summary(text):
    text = text or ""
    if text.lstrip().startswith("{"):
        return f"JSON output ({len(text.splitlines())} lines)"
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for line in reversed(lines):
        if line in ("}", "{") or line.startswith('"'):
            continue
        return line[:160]
    return ""


def map_verify_exit(code):
    if code == 0:
        return PASS
    if code == 1:
        return FAIL
    if code == 2:
        return NE
    return FAIL


def verify_command(check, project, root):
    target_root = root if check.get("kind") == "verify" else WORKFLOW_ROOT
    # selftest 的预期坏样本在 --strict 下会改变退出语义；严格度只作用于 all/普通检查
    strict = " --strict" if project.get("strict") and check.get("arg") != "selftest" else ""
    cmd = (f"{shlex.quote(sys.executable)} "
           f"{shlex.quote(os.path.join(WORKFLOW_ROOT, 'scripts', 'verify.py'))} "
           f"{check.get('arg', 'all')} --root {shlex.quote(target_root)}{strict}")
    return cmd, target_root


def project_commands(project):
    cmds = list(project.get("test_commands") or [])
    if cmds:
        return cmds
    default = DEFAULT_TEST_COMMANDS.get((project.get("language") or "").lower())
    return [default] if default else []


def run_check(check, root, project):
    kind = check.get("kind")
    cid = check.get("id") or kind
    if kind in ("verify", "workflow-verify"):
        target_root = root if kind == "verify" else WORKFLOW_ROOT
        # selftest 的预期坏样本在 --strict 下会改变退出语义；严格度只作用于 all/普通检查
        strict = " --strict" if project.get("strict") and check.get("arg") != "selftest" else ""
        cmd = (f"{shlex.quote(sys.executable)} "
               f"{shlex.quote(os.path.join(WORKFLOW_ROOT, 'scripts', 'verify.py'))} "
               f"{check.get('arg', 'all')} --root {shlex.quote(target_root)}{strict}")
        code, out, err, dur = run(cmd, cwd=target_root)
        status = map_verify_exit(code)
        return {"id": cid, "kind": kind, "command": cmd, "status": status,
                "exit_code": code, "duration_s": dur,
                "summary": tail_summary(out) or tail_summary(err),
                "stderr_tail": "\n".join(err.strip().splitlines()[-5:])}
    if kind == "project":
        cmds = project_commands(project)
        if not cmds:
            return {"id": cid, "kind": kind, "command": "", "status": NE,
                    "exit_code": None, "duration_s": 0,
                    "summary": "项目未配置 test_commands 且 language 无可推导默认命令 ⇒ NOT EVALUATED"}
        results = []
        for cmd in cmds:
            code, out, err, dur = run(cmd, cwd=root)
            results.append((cmd, code, out, err, dur))
        failed = [r for r in results if r[1] != 0]
        status = PASS if not failed else FAIL
        return {"id": cid, "kind": kind,
                "command": "; ".join(cmds), "status": status,
                "exit_code": 0 if status == PASS else 1,
                "duration_s": round(sum(r[4] for r in results), 2),
                "summary": f"{len(results) - len(failed)}/{len(results)} 项目命令通过"}
    # command
    requires = check.get("requires") or []
    missing = [r for r in requires if not shutil.which(r)]
    if missing:
        return {"id": cid, "kind": kind, "command": check.get("command", ""), "status": NE,
                "exit_code": None, "duration_s": 0,
                "summary": f"缺依赖 {missing} ⇒ {check.get('not_evaluated_reason', 'NOT EVALUATED')}"}
    cmd = check.get("command") or ""
    code, out, err, dur = run(cmd, cwd=root)
    if code == 0:
        status = PASS
    elif code in (check.get("not_evaluated_exit_codes") or []):
        status = NE
    else:
        status = FAIL
    return {"id": cid, "kind": kind, "command": cmd, "status": status,
            "exit_code": code, "duration_s": dur,
            "summary": tail_summary(out) or tail_summary(err),
            "stderr_tail": "\n".join(err.strip().splitlines()[-5:])}


def summarize(results, allowed):
    # 任何 FAIL 都必须让 CI 失败：optional 只表示"未评估可容忍"，不表示"失败可忽略"
    failed = [r for r in results if r["status"] == FAIL]
    ne = [r for r in results if r["status"] in (NE, SKIP) and r["id"] not in allowed
          and r.get("required", True)]
    if failed:
        return FAIL, 1
    if ne:
        return NE, 2
    return PASS, 0


def main(argv=None):
    root_default = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    ap = argparse.ArgumentParser(description="CI 检查入口")
    ap.add_argument("--root", default=root_default)
    ap.add_argument("--config", default="")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)

    cfg = load_config(args.config)
    if args.list:
        for check in cfg["checks"]:
            print(f"{check.get('id')}: kind={check.get('kind')} required={check.get('required', True)} "
                  f"command={check.get('command') or check.get('arg') or '(project)'}")
        return 0

    allowed = set(cfg.get("not_evaluated_policy", {}).get("allowed", []))
    results = []
    for check in cfg["checks"]:
        item = run_check(check, args.root, cfg["project"])
        item["required"] = check.get("required", True)
        results.append(item)
        if not args.json:
            print(f"{item['status']:<14} {item['id']:<24} {item.get('summary', '')[:100]}")

    status, code = summarize(results, allowed)
    payload = {
        "status": status,
        "exit_code": code,
        "project": cfg["project"],
        "checks": results,
        "not_evaluated_allowed": sorted(allowed),
        "note": "NOT EVALUATED / SKIP 不计为 PASS；CI 退出码 2 表示未评估，不得当 0 使用。",
    }
    if args.json:
        print(C.dump_json(payload))
    else:
        print(f"\nRESULT={status} exit={code}")
        ne = [r["id"] for r in results if r["status"] in (NE, SKIP)]
        if ne:
            print("未评估 / 跳过：" + ", ".join(ne))
    return code


if __name__ == "__main__":
    sys.exit(main())
