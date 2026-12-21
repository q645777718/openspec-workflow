#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw verify --fresh —— 冷上下文验收执行器（S1）

把「验收」从「同一个会话里自证」改成「独立进程 + 独立 worktree + 白名单输入」。

三条硬约束（对应验收 A1 / A3 / A4）：

1. **隔离（A1）**：验收跑在 `git worktree` 出来的独立目录里；
   `HOME` / `TMPDIR` 重定向到临时目录；`CLINE_*` / `OPENSPEC_*` /
   `ANTHROPIC_*` / `OPENAI_*` 等会话变量一律剔除。
2. **可复算（A3）**：每条 check 都记录 `cmd` + `rc` + `out_sha256`，
   任何人可在同一沙箱里复跑并比对退出码。
3. **只读（A4）**：验收结束后沙箱的 `git status --porcelain` 必须为空；
   非空即意味着「边验边改」，该份验收作废。

输入白名单（`--inputs` 只能取子集，不在名单里的名字直接拒绝）：:

    plan.md        # 验收标准（DoD），只读
    requirement-trace.md
    tests/         # 测试入口

**不**挂载 `design.md` / `review-report.md` / 会话历史 —— 这些会让验收方
替实现找理由。

用法::

    python3 scripts/osw_verify.py --change openspec/changes/<name> \\
        --out /tmp/verdict.json [--checks build,test,specs] \\
        [--python /path/to/python] [--keep] [--audit-inputs] [--json]

退出码：``0`` = pass，``1`` = fail，``2`` = not_evaluated（无 FAIL 但有未评估项）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SCHEMA = "osw.verdict.v1"
REPO_ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- 输入白名单
# 只有这些名字允许进入沙箱；其余一律拒绝（防污染的核心）。
ALLOWED_INPUTS = ("plan.md", "requirement-trace.md", "tests")

# 必须剔除的子进程环境变量（防读到开发会话 / 历史 / 凭据）
STRIP_PREFIXES = (
    "CLINE_",
    "OPENSPEC_",
    "ANTHROPIC_",
    "OPENAI_",
    "SCNET_",
    "AWS_",
    "GITHUB_TOKEN",
)
STRIP_NAMES = {"PYTHONPATH", "PYTHONSTARTUP", "VIRTUAL_ENV"}

# 允许透传的最小环境
ENV_KEEP = ("PATH", "LANG", "LC_ALL", "LC_CTYPE", "TZ", "SYSTEMROOT", "COMSPEC")

# ---------------------------------------------------------------- 静态检查
CONFLICT_RE = re.compile(r"^(?:[+\- ])?(<<<<<<<|=======|>>>>>>>)", re.M)
SECRET_RE = re.compile(
    r"(?i)\b(api[_-]?key|secret|passwd|password|access[_-]?token)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}"
)


class VerificationError(RuntimeError):
    """验收流程本身无法继续（区别于 check 失败）。"""


# ---------------------------------------------------------------- 工具函数
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(repo: str | Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and proc.returncode != 0:
        raise VerificationError(f"git {' '.join(args)} 失败：{proc.stderr.strip()}")
    return proc


def clean_env(home: Path) -> tuple[dict[str, str], list[str]]:
    """返回（白名单环境, 被剔除的变量名列表）。"""
    stripped: list[str] = []
    env: dict[str, str] = {}
    for key, value in os.environ.items():
        if key in STRIP_NAMES or any(key.startswith(p) for p in STRIP_PREFIXES):
            stripped.append(key)
            continue
        if key in ENV_KEEP:
            env[key] = value
    tmp = home / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    env["HOME"] = str(home)
    env["TMPDIR"] = str(tmp)
    env.setdefault("PATH", "/usr/bin:/bin:/usr/sbin:/sbin")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env, sorted(stripped)


def normalize_inputs(names: list[str]) -> list[str]:
    """白名单校验；任何越界名字直接拒绝。"""
    out: list[str] = []
    for raw in names:
        name = raw.strip().rstrip("/")
        if not name:
            continue
        if name not in ALLOWED_INPUTS:
            raise VerificationError(
                f"输入 {name!r} 不在白名单内（允许：{', '.join(ALLOWED_INPUTS)}）"
                "；拒绝挂载可污染验收判断的产物"
            )
        out.append(name)
    return out


def build_patch(repo: Path, out: Path) -> tuple[Path, list[str]]:
    """生成 `git diff HEAD` 补丁（含未跟踪新文件），返回未跟踪文件清单。"""
    chunks = [_git(repo, "diff", "HEAD", "--binary").stdout]
    untracked = [
        line
        for line in _git(repo, "ls-files", "--others", "--exclude-standard").stdout.splitlines()
        if line.strip()
    ]
    skipped: list[str] = []
    for rel in untracked:
        path = repo / rel
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            skipped.append(rel)
            continue
        lines = text.splitlines(keepends=True)
        body = "".join("+" + ln if ln.endswith("\n") else "+" + ln + "\n" for ln in lines)
        if text and not text.endswith("\n"):
            body = body.rstrip("\n") + "\n\\ No newline at end of file\n"
        chunks.append(
            f"diff --git a/{rel} b/{rel}\n"
            f"new file mode 100644\n"
            f"--- /dev/null\n"
            f"+++ b/{rel}\n"
            f"@@ -0,0 +1,{len(lines)} @@\n{body}"
        )
    out.write_text("".join(chunks), encoding="utf-8")
    return out, [u for u in untracked if u not in skipped]


def review_patch(text: str) -> list[str]:
    """补丁卫生检查（纯函数；按文件分段，测试/文档目录只查冲突标记）。"""
    problems: list[str] = []
    if CONFLICT_RE.search(text):
        problems.append("补丁含未解决的冲突标记")

    current = ""
    trailing = 0
    secret_hit = ""
    for line in text.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
            continue
        if not line.startswith("+") or line.startswith("+++"):
            continue
        # 测试/文档里的⊥样本不属于生产密钥，跳过
        if current.startswith(("tests/", "docs/")):
            continue
        if not secret_hit and SECRET_RE.search(line):
            secret_hit = current
        if line.rstrip() != line:
            trailing += 1

    if secret_hit:
        problems.append(f"补丁疑似新增硬编码密钥/口令（{secret_hit}）")
    if trailing:
        problems.append(f"{trailing} 行新增内容带行尾空白")
    return problems


# ---------------------------------------------------------------- 沙箱
def make_sandbox(repo: Path, sandbox: Path, ref: str) -> str:
    sandbox.parent.mkdir(parents=True, exist_ok=True)
    _git(repo, "worktree", "add", "--detach", str(sandbox), ref)
    return _git(sandbox, "rev-parse", "HEAD").stdout.strip()


def apply_patch(sandbox: Path, patch: Path) -> tuple[bool, str]:
    if not patch.read_text(encoding="utf-8").strip():
        return True, ""
    proc = _git(sandbox, "apply", "--binary", "--whitespace=nowarn", str(patch), check=False)
    return proc.returncode == 0, (proc.stdout + proc.stderr).strip()


def copy_inputs(change_dir: Path, sandbox: Path, names: list[str]) -> tuple[dict, list[str]]:
    hashes: dict[str, str] = {}
    missing: list[str] = []
    for name in names:
        src = change_dir / name
        if not src.exists():
            missing.append(name)
            continue
        dst = sandbox / name
        if src.is_dir():
            if dst.exists():
                shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(src, dst)
            hashes[name] = sha256_bytes(
                b"".join(sorted(p.read_bytes() for p in src.rglob("*") if p.is_file()))
            )
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            hashes[name] = sha256_file(src)
    return hashes, missing


# ---------------------------------------------------------------- 检查项
# 约定：构造器返回 ``None`` 表示「本仓不具备执行条件」⇒ 如实记 not_evaluated 并给原因。
# 旧实现把 lint/types/perf 写死为 None，而默认 checks 又包含它们 ⇒ 任何仓都恒
# not_evaluated ⇒ ship 永不可达。现在改为按可用性自适应（见 available_checks）。
TOOL_VERIFY = Path(__file__).with_name("verify.py")


def _check_build(python: str, base: Path = Path(".")) -> list[str]:
    """编译存在的 Python 源码目录；没有约定目录就编当前目录（排除 venv/依赖）。"""
    argv = [python, "-m", "compileall", "-q"]
    for cand in ("scripts", "src", "app", "lib"):
        if (base / cand).is_dir():
            return argv + [cand]
    return argv + [".", "-x", r"(^|/)(\.venv|venv|node_modules|\.git)/"]


def _pytest_available(python: str) -> bool:
    try:
        return subprocess.run([python, "-c", "import pytest"], capture_output=True,
                              timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _tests_dir(base: Path = Path(".")) -> Path | None:
    for cand in ("tests", "test"):
        if (base / cand).is_dir():
            return base / cand
    return None


def _check_test(python: str, base: Path = Path(".")) -> list[str] | None:
    """有 tests/ 就算适用（解释器缺 pytest 由 run_checks 记 not_evaluated，不判红）。"""
    d = _tests_dir(base)
    if d is None:
        return None
    return [python, "-m", "pytest", "-q", str(d.name), "--tb=no", "-p", "no:cacheprovider"]


def _check_specs(python: str, base: Path = Path(".")) -> list[str] | None:
    """规约漂移：用**工具仓**的 verify.py 核对沙箱（目标仓）的 openspec 产物。

    需目标仓自带 ``scripts/invariants.json``（接入规则集的仓才有「规约」可漂移）；
    verify.py 的 load_cfg 从 ``<root>/scripts/invariants.json`` 取规则，缺了必然抛异常。
    普通业务仓不纳入本项 ⇒ 不因「没接入规则集」把验收判红。
    """
    if not (base / "scripts" / "invariants.json").is_file():
        return None
    if not (base / "openspec" / "config.yaml").is_file():
        return None
    return [python, str(TOOL_VERIFY), "specs", "--root", "."]


def _check_lint(python: str, base: Path = Path(".")) -> list[str] | None:
    exe = shutil.which("ruff")
    return [exe, "check", "."] if exe else None


def _check_types(python: str, base: Path = Path(".")) -> list[str] | None:
    if shutil.which("mypy"):
        return [python, "-m", "mypy", "."]
    exe = shutil.which("pyright")
    return [exe, "."] if exe else None


def _check_perf(python: str, base: Path = Path(".")) -> list[str] | None:
    for cand in ("benchmarks", "perf"):
        if (base / cand).is_dir():
            return [python, "-m", "pytest", "-q", cand, "--tb=no", "-p", "no:cacheprovider"]
    return None


def _check_deps(python: str, base: Path = Path(".")) -> list[str]:
    snippet = (
        "import json,pathlib,sys;"
        "bad=[];\n"
        "for p in pathlib.Path('.').rglob('*.json'):\n"
        "    if 'node_modules' in p.parts or '.venv' in p.parts or p.stat().st_size == 0:\n"
        "        continue\n"
        "    try:\n"
        "        json.loads(p.read_text(encoding='utf-8'))\n"
        "    except Exception as exc:\n"
        "        bad.append(f'{p}: {exc}')\n"
        "print('\\n'.join(bad))\n"
        "sys.exit(1 if bad else 0)"
    )
    return [python, "-c", snippet]


# id -> (构造命令 | None=未评估, 中文名, 未评估原因)
CHECK_SPECS: dict[str, tuple] = {
    "build": (_check_build, "字节码编译", "无法编译"),
    "test": (_check_test, "单元/集成测试",
             "未找到 tests/ 目录，或该解释器未安装 pytest（pip install -r requirements-dev.txt）"),
    "specs": (_check_specs, "规约漂移", "目标仓未接入 verify.py 规则集（缺 scripts/invariants.json）"),
    "deps": (_check_deps, "依赖清单可解析", ""),
    "lint": (_check_lint, "静态检查", "未安装 ruff（安装后自动纳入默认检查）"),
    "types": (_check_types, "类型检查", "未安装 mypy/pyright（安装后自动纳入默认检查）"),
    "perf": (_check_perf, "性能基准", "未找到 benchmarks/ 或 perf/ 目录"),
}

# 默认档的候选顺序；实际纳入看 available_checks（避免默认恒 not_evaluated）
DEFAULT_ORDER = ("build", "test", "specs", "deps", "diff-review", "lint", "types", "perf")


# 「结构上不适用」的检查：仓里没有对应物件，不是环境缺工具 ⇒ 默认不纳入，也不判 not_evaluated
STRUCTURAL = ("test", "specs", "perf")


def applicable(repo: Path, check_id: str) -> bool:
    if check_id == "diff-review":
        return True
    if check_id == "test":
        return _tests_dir(repo) is not None
    builder = CHECK_SPECS[check_id][0]
    return builder is not None and builder(sys.executable, repo) is not None


def filter_profile(repo: Path, selected: list[str]) -> list[str]:
    """按 profile 取检查时，剔除**结构上不适用**的项（如普通仓没有 spec 规则集）。

    与 ``available_checks`` 的区别：这里只剔除「仓里根本没有该物件」的项；
    环境缺工具（ruff/mypy）仍保留在 profile 里，如实报 not_evaluated，
    因为「装了就能判」和「本仓没有这项」是两回事，不该混为一谈。
    """
    return [c for c in selected if c not in STRUCTURAL or applicable(repo, c)]


def available_checks(repo: Path) -> list[str]:
    """目标仓「本机确实能判」的检查子集；只看仓内容与 PATH，不联网。"""
    selected: list[str] = []
    for check_id in DEFAULT_ORDER:
        if check_id == "diff-review":
            selected.append(check_id)
            continue
        builder, _name, _reason = CHECK_SPECS[check_id]
        if builder is not None and builder(sys.executable, repo) is not None:
            selected.append(check_id)
    return selected


def run_checks(
    sandbox: Path,
    env: dict[str, str],
    python: str,
    selected: list[str],
    patch_text: str,
    timeout: int,
) -> list[dict]:
    # test 项的「有没有 tests/」「装没装 pytest」必须锚定 **sandbox（目标仓）**，
    # 而不是进程 cwd。第 5 轮验收 N1：`cd /tmp && osw check --repo <目标仓>` 时，
    # cwd 解析出「无 tests」→ test 被记 not_evaluated，必失败测试的红被漏报。
    tests_here = _tests_dir(sandbox)
    pytest_here = _pytest_available(python)
    results: list[dict] = []
    for check_id in selected:
        if check_id == "diff-review":
            problems = review_patch(patch_text)
            results.append(
                {
                    "id": "diff-review",
                    "name": "补丁卫生",
                    "status": "fail" if problems else "pass",
                    "cmd": "review_patch(diff)",
                    "rc": 1 if problems else 0,
                    "out_sha256": sha256_bytes("".join(problems).encode()),
                    "duration_ms": 0,
                    "detail": problems,
                }
            )
            continue
        builder, name, reason = CHECK_SPECS.get(check_id, (None, check_id, "未知检查"))
        if check_id == "test" and tests_here is not None and not pytest_here:
            # 环境缺口 ≠ 代码红：缺运行器记 not_evaluated（exit 2），给可行动 FIX
            results.append(
                {
                    "id": "test",
                    "name": name,
                    "status": "not_evaluated",
                    "cmd": "",
                    "rc": None,
                    "out_sha256": "",
                    "duration_ms": 0,
                    "detail": [f"该解释器未安装 pytest：{python}；"
                               "装 `pip install -r requirements-dev.txt` 或 --python 指向已装解释器"
                               f"（目标仓 tests/ = {tests_here}）"],
                }
            )
            continue
        # builder 一律锚定 sandbox（目标仓/worktree），不用进程 cwd——
        # 否则 `cd /tmp && osw check --repo <仓>` 会把「目标仓没有 tests/」误判成
        # not_evaluated（漏报红），build/deps 也会扫到 cwd 的无关文件。
        argv = builder(python, sandbox) if builder is not None else None
        if argv is None:
            if reason == "":
                reason = "本仓不具备执行条件"

            results.append(
                {
                    "id": check_id,
                    "name": name,
                    "status": "not_evaluated",
                    "cmd": "",
                    "rc": None,
                    "out_sha256": "",
                    "duration_ms": 0,
                    "detail": [reason],
                }
            )
            continue
        t0 = time.time()
        try:
            proc = subprocess.run(
                argv,
                cwd=str(sandbox),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            rc, out = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
        except subprocess.TimeoutExpired:
            rc, out = 124, f"timeout after {timeout}s"
        results.append(
            {
                "id": check_id,
                "name": name,
                "status": "pass" if rc == 0 else "fail",
                "cmd": " ".join(argv),
                "rc": rc,
                "out_sha256": sha256_bytes(out.encode()),
                "duration_ms": int((time.time() - t0) * 1000),
                "detail": [] if rc == 0 else _tail(out),
            }
        )
    return results


def _tail(text: str, limit: int = 12) -> list[str]:
    lines = [ln for ln in text.splitlines() if ln.strip()]
    return lines[-limit:]


def classify_checks(current: list[dict], baseline: list[dict]) -> tuple[list[dict], list[str]]:
    """基线差分：基线也红的检查降级为 ``known_failure``，不阻断本次验收。

    只对「本次改动引入的红」负责——否则历史红会永久阻塞，验收器不可用。
    """
    base_failed = {c["id"] for c in baseline if c["status"] == "fail"}
    known: list[str] = []
    for check in current:
        if check["status"] == "fail" and check["id"] in base_failed:
            check["status"] = "known_failure"
            known.append(check["id"])
    return current, known


# ---------------------------------------------------------------- 主流程
def build_verdict(
    *,
    change: Path,
    sandbox: Path,
    base_ref: str,
    head_sha: str,
    env_stripped: list[str],
    inputs: dict,
    missing: list[str],
    untracked: list[str],
    checks: list[dict],
    diff_after: str,
    apply_ok: bool,
    apply_detail: str,
    sandbox_manifest: list[str],
    known_failures: list[str] | None = None,
    baseline: dict | None = None,
) -> dict:
    if not apply_ok:
        checks = [
            {
                "id": "apply",
                "name": "补丁应用",
                "status": "fail",
                "cmd": "git apply --binary diff.patch",
                "rc": 1,
                "out_sha256": sha256_bytes(apply_detail.encode()),
                "duration_ms": 0,
                "detail": _tail(apply_detail),
            }
        ] + checks

    blocking = [c["id"] for c in checks if c["status"] == "fail"]
    if blocking:
        verdict = "fail"
    elif diff_after.strip():
        verdict = "fail"
        blocking = ["readonly"]
        checks.append(
            {
                "id": "readonly",
                "name": "验后只读",
                "status": "fail",
                "cmd": "git status --porcelain",
                "rc": 1,
                "out_sha256": sha256_bytes(diff_after.encode()),
                "duration_ms": 0,
                "detail": _tail(diff_after),
            }
        )
    elif any(c["status"] == "not_evaluated" for c in checks):
        verdict = "not_evaluated"
    else:
        verdict = "pass"

    return {
        "schema": SCHEMA,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "verdict": verdict,
        "change": str(change),
        "isolation": {
            "mode": "new-context",
            "sandbox": str(sandbox),
            "base_ref": base_ref,
            "head_sha": head_sha,
            "stripped_env": env_stripped,
            "allowed_inputs": list(ALLOWED_INPUTS),
        },
        "inputs": {**inputs, "untracked": untracked, "missing": missing},
        "sandbox_manifest": sandbox_manifest,
        "checks": checks,
        "blocking": blocking,
        "known_failures": known_failures or [],
        "baseline": baseline or {},
        "repro": [c["cmd"] for c in checks if c["cmd"]],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="osw verify --fresh：冷上下文验收执行器")
    parser.add_argument("--change", required=True,
                        help="change 目录：裸名 / 相对仓库根 / 绝对路径")
    parser.add_argument("--repo", default="",
                        help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")
    parser.add_argument("--fresh", action="store_true",
                        help="兼容别名：本命令本来就是冷上下文验收，加不加等价")
    parser.add_argument("--out", default="", help="verdict.json 输出路径")
    parser.add_argument(
        "--checks",
        default="auto",
        help="要跑的检查（逗号分隔）；auto = 按目标仓实况自适应（默认）",
    )
    parser.add_argument("--inputs", default="plan.md", help="白名单输入（逗号分隔）")
    parser.add_argument("--base", default="HEAD", help="沙箱基线 ref")
    parser.add_argument(
        "--baseline-ref",
        default="",
        help="基线 ref（可选）；提供时先在不打补丁的基线上跑同一组检查，用于差分历史红",
    )
    parser.add_argument("--python", default=sys.executable, help="沙箱内使用的解释器")
    parser.add_argument("--timeout", type=int, default=900, help="单条检查超时（秒）")
    parser.add_argument(
        "--reviewer-cmd",
        default="",
        help="冷评审命令（读 stdin 评审包、写 stdout 结论）；省略则用内置机械评审"
             "（可机判项，mechanism=builtin-mechanical）；--no-review 才记 NOT_EVALUATED",
    )
    parser.add_argument("--no-review", action="store_true",
                        help="跳过冷评审（review 记 not_evaluated；ship 需 --allow-unreviewed）")
    parser.add_argument("--reviewer-timeout", type=int, default=600)
    parser.add_argument("--keep", action="store_true", help="保留沙箱目录")
    parser.add_argument("--audit-inputs", action="store_true", help="打印输入/环境审计")
    parser.add_argument("--json", action="store_true", help="只输出 verdict JSON")
    args = parser.parse_args(argv)

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import osw_repo

    try:
        repo = osw_repo.resolve_repo(args.repo)
        osw_repo.require_git_repo(repo)
        change = osw_repo.resolve_change(repo, args.change)
    except osw_repo.RepoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    try:
        inputs = normalize_inputs([x for x in args.inputs.split(",") if x.strip()])
    except VerificationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.checks.strip().lower() == "auto":
        selected = available_checks(repo)
    else:
        selected = [c.strip() for c in args.checks.split(",") if c.strip()]
    unknown = [c for c in selected if c not in CHECK_SPECS and c != "diff-review"]
    if unknown:
        print(f"error: 未知检查：{', '.join(unknown)}", file=sys.stderr)
        return 1

    root = tempfile.mkdtemp(prefix="osw-verify-")
    sandbox = Path(root) / "wt"
    home = Path(root) / "home"
    home.mkdir(parents=True, exist_ok=True)
    env, stripped = clean_env(home)

    try:
        head_sha = make_sandbox(repo, sandbox, args.base)
    except (VerificationError, subprocess.SubprocessError) as exc:
        print(f"error: 无法创建沙箱：{exc}", file=sys.stderr)
        return 1

    patch, untracked = build_patch(repo, Path(root) / "diff.patch")
    apply_ok, apply_detail = apply_patch(sandbox, patch)
    input_hashes, missing = copy_inputs(change, sandbox, inputs)

    checks = run_checks(
        sandbox,
        env,
        args.python,
        selected,
        patch.read_text(encoding="utf-8"),
        args.timeout,
    )

    # 只读校验：只比较「跑检查前后」的差异——补丁本身带来的改动不算
    status_after_apply = _git(sandbox, "status", "--porcelain").stdout

    baseline_info: dict = {}
    known: list[str] = []
    if args.baseline_ref:
        base_sandbox = Path(root) / "baseline"
        try:
            base_sha = make_sandbox(repo, base_sandbox, args.baseline_ref)
            baseline_checks = run_checks(
                base_sandbox, env, args.python, selected, "", args.timeout
            )
            checks, known = classify_checks(checks, baseline_checks)
            baseline_info = {
                "ref": args.baseline_ref,
                "head_sha": base_sha,
                "failing": [c["id"] for c in baseline_checks if c["status"] == "fail"],
                "not_evaluated": [c["id"] for c in baseline_checks if c["status"] == "not_evaluated"],
            }
        except (VerificationError, subprocess.SubprocessError) as exc:
            baseline_info = {"ref": args.baseline_ref, "error": str(exc)}
        finally:
            if base_sandbox.exists():
                subprocess.run(
                    ["git", "-C", str(repo), "worktree", "remove", "--force", str(base_sandbox)],
                    capture_output=True,
                )

    if not args.no_review and not args.reviewer_cmd.strip():
        # 默认评审方：内置机械评审（可判红；语义质量仍需模型/人工，见 mechanism）
        import osw_review as R

        checks.append(R.builtin_review(change, patch.read_text(encoding="utf-8")))
    elif args.reviewer_cmd.strip():
        import osw_review as R

        try:
            checks.append(
                R.review(
                    change,
                    cmd=args.reviewer_cmd,
                    sandbox=sandbox,
                    env=env,
                    diff_text=patch.read_text(encoding="utf-8"),
                    timeout=args.reviewer_timeout,
                )
            )
        except Exception as exc:  # noqa: BLE001
            checks.append(
                {
                    "id": "review",
                    "name": "冷评审",
                    "status": "fail",
                    "cmd": args.reviewer_cmd,
                    "rc": None,
                    "out_sha256": "",
                    "duration_ms": 0,
                    "detail": [f"评审执行失败：{type(exc).__name__}: {exc}"],
                }
            )
    else:
        import osw_review as R

        checks.append(R._no_review_result(change, patch.read_text(encoding="utf-8")))

    diff_after = _git(sandbox, "status", "--porcelain").stdout
    mutation = ""
    if diff_after != status_after_apply:
        mutation = f"before:\n{status_after_apply}\nafter:\n{diff_after}"
    manifest = sorted(
        str(p.relative_to(sandbox))
        for p in sandbox.rglob("*")
        if p.is_file() and ".git" not in p.parts
    )

    verdict = build_verdict(
        change=change,
        sandbox=sandbox,
        base_ref=args.base,
        head_sha=head_sha,
        env_stripped=stripped,
        inputs={**input_hashes, "diff.patch": sha256_file(patch)},
        missing=missing,
        untracked=untracked,
        checks=checks,
        diff_after=mutation,
        apply_ok=apply_ok,
        apply_detail=apply_detail,
        sandbox_manifest=manifest[:200],
        known_failures=known,
        baseline=baseline_info,
    )

    text = json.dumps(verdict, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n", encoding="utf-8")

    if args.json:
        print(text)
    else:
        _print_summary(verdict, args.out, args.audit_inputs)

    if not args.keep:
        subprocess.run(
            ["git", "-C", str(repo), "worktree", "remove", "--force", str(sandbox)],
            capture_output=True,
        )
        shutil.rmtree(root, ignore_errors=True)

    return {"pass": 0, "fail": 1}.get(verdict["verdict"], 2)


def _print_summary(verdict: dict, out: str, audit: bool) -> None:
    icon = {"pass": "✅", "fail": "❌", "not_evaluated": "⏭️"}[verdict["verdict"]]
    print(f"{icon} verdict = {verdict['verdict']}  (change={Path(verdict['change']).name})")
    print(f"   isolation = {verdict['isolation']['mode']}  base = {verdict['isolation']['head_sha'][:12]}")
    if verdict.get("baseline"):
        base = verdict["baseline"]
        if base.get("error"):
            print(f"   baseline = {base['ref']} (不可用: {base['error'][:60]})")
        else:
            print(
                f"   baseline = {base['ref']}@{base['head_sha'][:12]}"
                f"  基线红 = {', '.join(base.get('failing') or ['(none)'])}"
            )
    if verdict.get("known_failures"):
        print(f"   历史红（不阻断）= {', '.join(verdict['known_failures'])}")
    if verdict["inputs"].get("missing"):
        print(f"   缺失输入 = {', '.join(verdict['inputs']['missing'])}")
    if verdict["inputs"].get("untracked"):
        print(f"   未跟踪文件（已纳入补丁）= {len(verdict['inputs']['untracked'])} 个")
    for check in verdict["checks"]:
        mark = {"pass": "✓", "fail": "✗", "not_evaluated": "·", "known_failure": "⚠"}[check["status"]]
        dur = f"{check['duration_ms']}ms" if check["duration_ms"] else ""
        print(f"   {mark} {check['id']:<12} {check['name']:<12} rc={check['rc']} {dur}")
        for line in (check["detail"] or [])[:3]:
            print(f"       {line[:150]}")
    if verdict["blocking"]:
        print(f"   阻断项 = {', '.join(verdict['blocking'])}")
    if verdict["isolation"]["stripped_env"]:
        print(f"   已剔除环境变量 = {len(verdict['isolation']['stripped_env'])} 个")
    if audit:
        print("   --- 审计 ---")
        print(f"   沙箱文件数 = {len(verdict['sandbox_manifest'])}")
        for name in verdict["sandbox_manifest"][:40]:
            print(f"     {name}")
        print(f"   剔除变量 = {', '.join(verdict['isolation']['stripped_env']) or '(none)'}")
    if out:
        print(f"   verdict → {out}")


if __name__ == "__main__":
    sys.exit(main())
