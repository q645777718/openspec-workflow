#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw learn —— 记忆循环（Phase 2）

五循环的最后一环：把 defect/返工/决策沉淀成跨 change 经验，
存 ``<repo>/.osw/memory.md``（人工可读、可提交、可 grep）。

- ``osw learn --note "…" [--kind defect|lesson|decision]`` 手动记一条
- ``osw learn --from-verdict <change>`` 把 verdict 的阻断项自动转成 defect 经验
- ``osw next`` 注入最近 5 条 → 下一轮 agent 带着"上次的坑"开工

用法::

    python3 scripts/osw_learn.py --note "compileall 对空目录返回非零，先建 scripts/" --kind lesson
    python3 scripts/osw_learn.py --from-verdict openspec/changes/<name>
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MEMORY = REPO_ROOT / ".osw" / "memory.md"


def _root(explicit: str = "") -> Path:
    """经验落点 = **目标仓**（旧实现写死在工具仓 ⇒ 你的项目的经验回流到工具仓）。"""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import osw_repo

    return osw_repo.resolve_repo(explicit)
KINDS = ("defect", "lesson", "decision")


def _now() -> str:
    return time.strftime("%Y-%m-%d", time.localtime())


def append(kind: str, note: str, change: str = "", *, root: Path = REPO_ROOT) -> str:
    if kind not in KINDS:
        raise ValueError(f"kind 越域：{kind!r}（允许 {', '.join(KINDS)}）")
    memory = root / ".osw" / "memory.md"
    memory.parent.mkdir(parents=True, exist_ok=True)
    line = f"- [{_now()}] [{kind}] {f'({change}) ' if change else ''}{note.strip()}\n"
    if not memory.exists():
        memory.write_text(
            "# Memory（跨 change 经验；osw learn 追加，osw next 注入）\n\n", encoding="utf-8"
        )
    with open(memory, "a", encoding="utf-8") as fh:
        fh.write(line)
    return str(memory)


def read_tail(limit: int = 5, *, root: Path = REPO_ROOT) -> list[str]:
    memory = root / ".osw" / "memory.md"
    if not memory.is_file():
        return []
    lines = [ln.strip() for ln in memory.read_text(encoding="utf-8").splitlines() if ln.strip().startswith("- ")]
    return lines[-limit:]


def from_verdict(change: Path, *, root: Path = REPO_ROOT) -> list[str]:
    """verdict 的阻断项 → defect 经验；返回写入的行。

    参数接受两种写法：change 目录，或该目录下的 `verdict.json` 文件本身。
    之前只接受目录，传文件就 `NotADirectoryError`（文档也没写清），
    故这里把歧义吃掉，让两种自然写法都成立。
    """
    path = Path(change).resolve()
    if path.is_file():
        if path.name != "verdict.json":
            raise ValueError(f"--from-verdict 需要 change 目录或 verdict.json：{path}")
        path = path.parent
    vpath = path / "verdict.json"
    if not vpath.is_file():
        raise FileNotFoundError(f"找不到 {vpath}（先跑 osw verify --json）")
    data = json.loads(vpath.read_text(encoding="utf-8"))
    change_name = data.get("change", path.name)
    written: list[str] = []
    if data.get("verdict") == "pass":
        append("lesson", "冷验收一次通过；本次 DoD/反向用例质量可复用", change_name, root=root)
        written.append("lesson: 冷验收一次通过")
        return written
    for check in data.get("checks", []):
        if check.get("status") != "fail":
            continue
        note = f"{check['id']} 红（rc={check.get('rc')}）：{(check.get('detail') or [''])[0][:160]}"
        append("defect", note, change_name, root=root)
        written.append(note)
    for known in data.get("known_failures", []):
        append("lesson", f"基线已知红 {known}，勿计入本次回归", change_name, root=root)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw learn", description="记忆循环")
    parser.add_argument("--note", default="")
    parser.add_argument("--kind", choices=KINDS, default="lesson")
    parser.add_argument("--change", default="")
    parser.add_argument("--repo", default="",
                        help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")
    parser.add_argument("--from-verdict", default="",
                        help="从该 change 目录（或其 verdict.json）提取经验")
    args = parser.parse_args(argv)

    try:
        import osw_repo as _R

        root = _root(args.repo)
        if args.from_verdict:
            raw = Path(args.from_verdict).expanduser()
            if raw.is_file():
                # verdict.json 文件写法：直接定位所在 change（第 5 轮 N2：
                # 先 resolve_change(required=True) 会把文件路径当 change 名拒绝）
                change = raw.parent
            else:
                change = _R.resolve_change(root, args.from_verdict)
            written = from_verdict(change, root=root)
            print(f"✅ 从 verdict 提取 {len(written)} 条经验 → {root / '.osw' / 'memory.md'}")
            for w in written:
                print(f"   - {w}")
            return 0
        if not args.note.strip():
            parser.error("--note 不能为空（或改用 --from-verdict）")
        append(args.kind, args.note, args.change, root=root)
        print(f"✅ 已记入 {root / '.osw' / 'memory.md'}\n   - [{args.kind}] {args.note.strip()}")
        return 0
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001  (osw_repo.RepoError 等，统一可读报错)
        print(f"❌ {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
