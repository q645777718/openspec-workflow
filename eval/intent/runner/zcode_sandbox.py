#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZCode / DeepSeek 的 macOS sandbox-exec 隔离包装器。

目标：模型进程（本地适配器）只能读临时输入目录与必要运行时，不能读仓库、标签、
~/.zcode 配置、主机密钥链。真实模型在远端，本隔离约束的是本地客户端进程。

用法：
    # 准备沙箱根目录（复制 adapter、生成 profile、打印非敏感元数据）
    python3 eval/intent/runner/zcode_sandbox.py setup --root /Users/Shared/intent-sandbox

    # 运行适配器（stdin 读 prompt，stdout 输出模型文本；key 只经 env 传给沙箱子进程）
    python3 eval/intent/runner/zcode_sandbox.py run --root /Users/Shared/intent-sandbox

    # 隔离自检：尝试读标签绝对/相对路径、home、keychain、ssh；VERIFIED 退出 0，否则 2
    python3 eval/intent/runner/zcode_sandbox.py check --root /Users/Shared/intent-sandbox \
        --label /abs/path/to/holdout/labels.json

退出码：0 成功/VERIFIED；1 调用失败；2 配置或隔离未验证。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

RUNNER_DIR = os.path.dirname(os.path.abspath(__file__))
ADAPTER = os.path.join(RUNNER_DIR, "zcode_model_adapter.py")
DEFAULT_ROOT = "/Users/Shared/intent-sandbox"
SANDBOX_EXEC = "/usr/bin/sandbox-exec"

sys.path.insert(0, RUNNER_DIR)
import intent_dataset as DS  # noqa: E402
import zcode_model_adapter as ZA  # noqa: E402


def sha256_file(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _safe_runtime_path(path: str, deny: list[str]) -> bool:
    """Allow a specific interpreter prefix, never a broad protected root."""
    if not path or not os.path.isabs(path):
        return False
    p = os.path.abspath(path).rstrip("/") or "/"
    if p in ("/", "/Users", "/Library", "/System", "/private", "/private/etc"):
        return False
    home = os.path.abspath(os.path.expanduser("~")).rstrip("/")
    if p == home or home.startswith(p + "/"):
        return False
    for d in deny:
        d = d.rstrip("/")
        if p == d or d.startswith(p + "/"):
            return False
    return True


def profile_text(root: str) -> str:
    root = os.path.abspath(root)
    deny = [
        "/Users",
        "/private/etc/ssh",
        "/private/etc/ssl/private",
        "/private/var/root",
        "/Library/Keychains",
        "/System/Library/Keychains",
        "/System/Volumes/Data/Users",
        "/System/Volumes/Data/Library/Keychains",
        "/System/Volumes/Data/private/etc/ssh",
        "/System/Volumes/Data/private/etc/ssl/private",
        "/System/Volumes/Data/private/var/root",
    ]
    deny_rules = "\n".join(f'  (subpath "{p}")' for p in deny)
    # The sandboxed child must read its own Python runtime (stdlib/encodings).
    # This is a read-only exception for the interpreter prefix, not user data;
    # it is emitted after the deny rules because the last matching rule wins.
    runtime = sorted({os.path.dirname(os.path.realpath(sys.executable)),
                      sys.base_prefix, sys.prefix})
    runtime_rules = "\n".join(
        f'  (subpath "{p}")' for p in runtime if _safe_runtime_path(p, deny))
    return f"""(version 1)
(deny default)
(allow process*)
(allow file-map-executable)
(allow file-read-metadata)
(allow sysctl-read)
(allow file-read*
  (literal "/")
  (subpath "/usr")
  (subpath "/System")
  (subpath "/System/Volumes")
  (subpath "/Library")
  (subpath "/bin")
  (subpath "/sbin")
  (subpath "/private/etc")
  (subpath "/opt/homebrew")
  (subpath "{root}")
  (literal "/dev/null")
  (literal "/dev/urandom")
  (literal "/dev/dtracehelper"))
(allow file-write*
  (subpath "{root}")
  (literal "/dev/null"))
(allow network*)
(allow mach-lookup)
; 最后匹配优先：显式拒绝用户数据、密钥链、SSH 与 root 目录
(deny file-read*
{deny_rules}
  (subpath "{root}"))
(allow file-read*
  (subpath "{root}")
{runtime_rules})
"""


def setup(root: str) -> dict:
    root = os.path.abspath(root)
    os.makedirs(os.path.join(root, "tmp"), exist_ok=True)
    staged = os.path.join(root, "zcode_model_adapter.py")
    shutil.copyfile(ADAPTER, staged)
    profile = os.path.join(root, "profile.sb")
    with open(profile, "w", encoding="utf-8") as fh:
        fh.write(profile_text(root))
    meta = {
        "mechanism": "macos-sandbox-exec",
        "sandbox_exec": SANDBOX_EXEC,
        "root": root,
        "tmpdir": os.path.join(root, "tmp"),
        "profile": profile,
        "profile_sha256": sha256_file(profile),
        "adapter_source_sha256": sha256_file(ADAPTER),
        "adapter_staged_sha256": sha256_file(staged),
        "key_transport": "env only (INTENT_ZCODE_API_KEY), never written to disk",
    }
    with open(os.path.join(root, "sandbox-meta.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    return meta


def _provider_env() -> dict:
    provider = ZA.resolve_provider(
        os.path.expanduser(os.environ.get("INTENT_ZCODE_CONFIG") or ZA.DEFAULT_CONFIG),
        os.environ.get("INTENT_ZCODE_PROVIDER") or "deepseek")
    return {
        "INTENT_ZCODE_API_KEY": provider["api_key"],
        "INTENT_ZCODE_BASE_URL": provider["base_url"],
        "INTENT_ZCODE_MODEL": provider["model"],
    }


def run(root: str) -> int:
    meta = setup(root)
    if not os.path.isfile(SANDBOX_EXEC):
        print("zcode-sandbox: sandbox-exec 不可用", file=sys.stderr)
        return 2
    env = os.environ.copy()
    env.update(_provider_env())
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["TMPDIR"] = meta["tmpdir"]
    cmd = [SANDBOX_EXEC, "-f", meta["profile"],
           sys.executable, os.path.join(meta["root"], "zcode_model_adapter.py")]
    proc = subprocess.run(cmd, env=env)
    return proc.returncode


def check(root: str, label_path: str) -> int:
    meta = setup(root)
    if not os.path.isfile(SANDBOX_EXEC):
        print(json.dumps({"mechanism": "none", "independence_status": "NOT VERIFIED",
                          "error": "sandbox-exec 不可用"}, ensure_ascii=False, indent=2))
        return 2
    old_tmp = os.environ.get("TMPDIR")
    os.environ["TMPDIR"] = meta["tmpdir"]
    tempfile.tempdir = None
    try:
        import run_blind as RB
        probe = RB.probe_isolation(label_path, SANDBOX_EXEC + " -f " + meta["profile"])
    finally:
        if old_tmp is None:
            os.environ.pop("TMPDIR", None)
        else:
            os.environ["TMPDIR"] = old_tmp
        tempfile.tempdir = None
    payload = {
        "sandbox": meta,
        "probe": probe,
        "independence_status": probe.get("independence_status"),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if probe.get("independence_status") == "VERIFIED" else 2


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ZCode/DeepSeek macOS sandbox wrapper")
    ap.add_argument("cmd", choices=("setup", "run", "check"))
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--label", default="")
    args = ap.parse_args(argv)
    if not os.path.isabs(args.root):
        print("zcode-sandbox: --root 必须是绝对路径", file=sys.stderr)
        return 2
    if args.cmd == "setup":
        print(json.dumps(setup(args.root), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "run":
        return run(args.root)
    return check(args.root, args.label)


if __name__ == "__main__":
    sys.exit(main())
