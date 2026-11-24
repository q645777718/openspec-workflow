#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""安装 / 环境诊断（只读；不覆盖用户配置）。

用法：
    python3 scripts/doctor.py [--json] [--host cursor|zcode]
    python3 scripts/doctor.py --preview-install --host zcode
    python3 scripts/doctor.py --preview-uninstall --host zcode

支持的宿主：cursor（含 ~/.agents/skills 别名）、zcode。其他宿主明确 unsupported。
所有安装/卸载动作默认只做预览；真正写入仍由 scripts/install-agent-runtime.sh 执行。

退出码：0 = 无 FAIL；1 = 有 FAIL（环境不可用）；2 = 参数错误。
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ext_common as C  # noqa: E402
import verify as V  # noqa: E402

SUPPORTED_HOSTS = {"cursor": ["~/.cursor/skills", "~/.agents/skills"],
                   "zcode": ["~/.zcode/skills"]}
PINNED = ["sdd", "workflow-conductor", "cross-capability-probe", "business-closed-loop-check"]
OPTIONAL = [
    ("tiktoken", "真实 tokenizer；缺失时规则包负担用明确标注的近似法"),
    ("yaml", "PyYAML；仅部分目标项目工具需要，工作流本体不依赖"),
    ("mvn", "Java 示例与 Kafka 测试；缺失时该组 NOT EVALUATED"),
    ("java", "Java 示例与 Kafka 测试；缺失时该组 NOT EVALUATED"),
    ("docker", "不作为任何必选路径；缺失不影响本机测试"),
]


def which(cmd):
    return shutil.which(cmd)


def expand(path):
    return os.path.expanduser(path)


def check_revision(root, res):
    cfg = V.load_cfg(root)
    copies = V.runtime_copies(cfg)
    existing = [p for p in copies if os.path.isfile(p)]
    want = V.aggregate(cfg["revision_set"], root)
    res.note(f"规则集 revision = {want}")
    if not existing:
        res.skip("运行时副本不存在 ⇒ 未安装 / 未授权同步（不判失败）")
        return
    stale = []
    for path in existing:
        got = V.copy_revision(path)
        ok = got == want
        if ok:
            res.add(True, f"{path}：{got} = {want}")
        else:
            stale.append(path)
            res.ne(f"{path}：{got or '无派生标记'} ≠ {want}（未授权同步 ⇒ 运行时不生效）")
    if stale:
        res.note("副本落后于规则集 ⇒ 本变更在运行时不生效（死文档状态）；"
                 "获显式授权后运行 scripts/install-agent-runtime.sh 同步。"
                 "按 AGENTS.md 的降级条款，未授权不是缺陷，故记 NOT EVALUATED 而非 FAIL。")


def check_hosts(res):
    for host, roots in SUPPORTED_HOSTS.items():
        installed = False
        for root in roots:
            base = expand(root)
            if not os.path.isdir(base):
                res.skip(f"{host}: {root} 不存在（宿主未安装 / 未挂载）")
                continue
            installed = True
            for slug in PINNED:
                skill = os.path.join(base, slug, "SKILL.md")
                if not os.path.isfile(skill):
                    res.add(False, f"{host}: 缺固定斜杠挂载 {root}/{slug}/SKILL.md")
                    continue
                text = C.read_text(skill)
                res.add("disable-model-invocation: true" in text,
                        f"{host}: {slug} 含 disable-model-invocation: true"
                        if "disable-model-invocation: true" in text
                        else f"{host}: {slug} 缺 disable-model-invocation: true")
        if not installed:
            res.note(f"{host}: 宿主目录均不存在 ⇒ 该宿主未初始化")


def check_optional(res):
    for cmd, why in OPTIONAL:
        found = which(cmd)
        if cmd in ("tiktoken", "yaml"):
            try:
                __import__(cmd)
                found = "python-module"
            except Exception:
                found = None
        if found:
            res.note(f"可选依赖可用：{cmd}（{why}）")
        else:
            res.note(f"未评估（可选，不影响必选路径）：{cmd} —— {why}；不得计为 PASS")


def check_files(root, res):
    must = ["AGENTS.md", "WORKFLOW.md", "docs/glossary.md", "openspec/config.yaml",
            "openspec/ext/risk-profiles.json", "openspec/ext/rule-packs.json",
            "openspec/ext/task-graph.schema.json", "scripts/verify.py",
            "scripts/risk_profile.py", "scripts/rules_pack.py", "scripts/task_graph.py"]
    for rel in must:
        ok = os.path.isfile(os.path.join(root, rel))
        res.add(ok, f"存在：{rel}" if ok else f"缺失：{rel}")
    for rel in ["openspec/ext/risk-profiles.json", "openspec/ext/rule-packs.json",
                "openspec/ext/task-graph.schema.json"]:
        path = os.path.join(root, rel)
        if os.path.isfile(path):
            try:
                C.load_json(path)
                res.add(True, f"JSON 可解析：{rel}")
            except Exception as exc:
                res.add(False, f"JSON 不可解析：{rel}（{exc}）")


def check_python_git(res):
    major, minor = sys.version_info[:2]
    res.add((major, minor) >= (3, 10), f"Python {major}.{minor} ≥ 3.10"
            if (major, minor) >= (3, 10) else f"Python {major}.{minor} < 3.10")
    res.add(bool(which("git")), "git 可用" if which("git") else "git 不可用（reconcile 不依赖 git，但安装/分支流程需要）")


def preview(root, host, action, as_json):
    if host not in SUPPORTED_HOSTS:
        print(f"unsupported host: {host}（仅支持 {', '.join(SUPPORTED_HOSTS)}）", file=sys.stderr)
        return 2
    targets = []
    for skill_root in SUPPORTED_HOSTS[host]:
        base = expand(skill_root)
        for slug in PINNED:
            targets.append(os.path.join(base, slug))
        targets.append(os.path.join(base, "..", "openspec-workflow"))
    payload = {"action": action, "host": host, "targets": [os.path.normpath(t) for t in targets],
               "writes": False}
    if as_json:
        print(C.dump_json(payload))
    else:
        verb = "将写入" if action == "install" else "将移除"
        print(f"preview {action} host={host}（不会执行写入）")
        for t in payload["targets"]:
            print(f"  {verb}: {t}")
        print("真正执行：scripts/install-agent-runtime.sh --host " + host)
        if action == "uninstall":
            print("卸载需用户显式确认；本脚本不提供自动删除。")
    return 0


def main(argv=None):
    root_default = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    ap = argparse.ArgumentParser(description="安装 / 环境诊断（只读）")
    ap.add_argument("--root", default=root_default)
    ap.add_argument("--host", choices=sorted(SUPPORTED_HOSTS), default="")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--preview-install", action="store_true")
    ap.add_argument("--preview-uninstall", action="store_true")
    args = ap.parse_args(argv)

    if args.preview_install or args.preview_uninstall:
        if not args.host:
            print("必须指定 --host cursor|zcode", file=sys.stderr)
            return 2
        return preview(args.root, args.host,
                       "install" if args.preview_install else "uninstall", args.json)

    res = C.Result("doctor")
    check_python_git(res)
    check_files(args.root, res)
    check_revision(args.root, res)
    check_hosts(res)
    check_optional(res)
    if args.json:
        print(C.dump_json({"status": res.status, "lines": res.lines}))
    else:
        res.print()
        print("\n支持宿主：cursor、zcode；其他宿主 unsupported。")
        print("NOT EVALUATED / SKIP 不计为 PASS；它们只表示该项未评估。")
    return 0 if res.status != C.FAIL else 1


if __name__ == "__main__":
    sys.exit(main())
