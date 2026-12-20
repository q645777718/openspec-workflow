#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw state —— 阶段状态机与单一状态源（S4）

用 ``<change>/.harness/state.json`` 取代 ``workpad.md`` 里靠人维护的表格：
机器读写、可哈希、可复算。

阶段图（不可跳步）::

    S0 接需求 → S1 需求对齐 → S2 架构调研 → S3 开发评审
              → S4 实现 → S5 测试验收 → S6 归档

每个阶段只需 **1 个人写产物 + 若干机器产物**（合计 ≤ 7 个文件，对比现状 70 个）：

========  =================  ==============
阶段      必需产物            谁产出
========  =================  ==============
S0        issue.md           人
S1        plan.md            人
S2        design.md          人
S3        review.md          冷评审
S4        checks.json        ``osw check --out``
S5        verdict.json       ``osw verify --out``
S6        MANIFEST.json      归档脚本
========  =================  ==============

判定规则：
  * ``advance`` 只允许推进到**下一个**阶段（跳步/回退一律拒绝）
  * 必需产物缺失 ⇒ 拒绝推进，并列出缺哪些
  * 每次推进记录产物 sha256；``verify`` 复算，任何漂移 ⇒ 退出码 1

退出码：``0`` = 通过，``1`` = 不合法（跳步 / 缺产物 / 漂移）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

SCHEMA = "osw.state.v1"
PHASES = ["S0", "S1", "S2", "S3", "S4", "S5", "S6"]

REQUIRED: dict[str, list[str]] = {
    "S0": ["issue.md"],
    "S1": ["plan.md"],
    "S2": ["design.md"],
    "S3": ["review.md"],
    "S4": ["checks.json"],
    "S5": ["verdict.json"],
    "S6": ["MANIFEST.json"],
}

OWNERS = {
    "S0": "human",
    "S1": "human",
    "S2": "human",
    "S3": "cold-reviewer",
    "S4": "osw-check",
    "S5": "osw-verify",
    "S6": "archive",
}


class StateError(RuntimeError):
    """状态不合法（跳步 / 缺产物 / 未初始化）。"""


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def state_dir(change: Path) -> Path:
    return change / ".harness"


def state_path(change: Path) -> Path:
    return state_dir(change) / "state.json"


def legacy_path(change: Path) -> Path:
    return state_dir(change) / "legacy.json"


def _iter_artifacts(change: Path) -> dict[str, str]:
    """change 下除 .harness/ 外的所有文件 → sha256。"""
    out: dict[str, str] = {}
    for path in sorted(change.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(change)
        if rel.parts and rel.parts[0] == ".harness":
            continue
        out[str(rel)] = sha256_file(path)
    return out


def freeze(change: Path, *, reason: str = "") -> dict:
    """将旧 change 冻结为只读：记录全部产物哈希，后续任何改动都可检出。"""
    change = change.resolve()
    payload = {
        "schema": "osw.legacy.v1",
        "change": change.name,
        "frozen_at": _now(),
        "reason": reason or "旧模板产物，只读冻结；新 change 走 osw new",
        "artifacts": _iter_artifacts(change),
    }
    path = legacy_path(change)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def legacy_status(change: Path) -> dict | None:
    """返回冻结状态；未冻结返回 None。"""
    path = legacy_path(change)
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    recorded: dict[str, str] = data.get("artifacts", {})
    current = _iter_artifacts(change)
    drift = [rel for rel, want in recorded.items() if rel in current and current[rel] != want]
    missing = [rel for rel in recorded if rel not in current]
    extra = sorted(set(current) - set(recorded))
    return {
        "frozen_at": data.get("frozen_at"),
        "reason": data.get("reason", ""),
        "artifacts": len(recorded),
        "drift": drift,
        "missing": missing,
        "extra": extra,
    }


def load(change: Path) -> dict:
    path = state_path(change)
    if not path.is_file():
        raise StateError(f"未初始化：{path} 不存在（先跑 osw state init）")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise StateError(f"state.json 不可解析：{exc}") from exc


def save(change: Path, state: dict) -> None:
    state["updated_at"] = _now()
    path = state_path(change)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def init(change: Path, *, force: bool = False) -> dict:
    change = change.resolve()
    if state_path(change).exists() and not force:
        raise StateError(f"已初始化：{state_path(change)}（需要重置请加 --force）")
    state = {
        "schema": SCHEMA,
        "change": change.name,
        "created_at": _now(),
        "updated_at": _now(),
        "current": None,
        "phases": {},
        "history": [],
    }
    save(change, state)
    return state


def next_phase(current: str | None) -> str:
    if current is None:
        return PHASES[0]
    if current not in PHASES:
        raise StateError(f"未知阶段：{current!r}")
    idx = PHASES.index(current)
    if idx + 1 >= len(PHASES):
        raise StateError("已到终态 S6，无下一阶段")
    return PHASES[idx + 1]


def missing_artifacts(change: Path, phase: str) -> list[str]:
    return [name for name in REQUIRED[phase] if not (change / name).is_file()]


def advance(change: Path, phase: str, *, by: str = "", force: bool = False) -> dict:
    change = change.resolve()
    if phase not in PHASES:
        raise StateError(f"未知阶段：{phase!r}（允许 {', '.join(PHASES)}）")
    state = load(change)

    expected = next_phase(state["current"])
    if phase != expected and not force:
        raise StateError(
            f"不允许跳步/回退：当前 {state['current'] or '(未开始)'} ⇒ 只能推进到 {expected}，"
            f"收到 {phase}（确需强制请加 --force 并说明理由）"
        )
    if state["phases"].get(phase, {}).get("status") == "pass" and not force:
        raise StateError(f"{phase} 已通过（重复推进请加 --force）")

    missing = missing_artifacts(change, phase)
    if missing:
        raise StateError(f"{phase} 缺必需产物：{', '.join(missing)}")

    artifacts = {name: {"sha256": sha256_file(change / name)} for name in REQUIRED[phase]}
    state["phases"][phase] = {
        "status": "pass",
        "owner": by or OWNERS[phase],
        "at": _now(),
        "artifacts": artifacts,
    }
    state["current"] = phase
    state["history"].append(
        {"event": "advance", "phase": phase, "at": _now(), "artifacts": sorted(artifacts)}
    )
    save(change, state)
    return state


def verify(change: Path) -> dict:
    """复算每个已通过阶段的产物哈希，任何漂移都算失败。"""
    change = change.resolve()
    state = load(change)
    drift: list[str] = []
    missing: list[str] = []
    for phase in PHASES:
        entry = state["phases"].get(phase)
        if not entry:
            continue
        for name, meta in entry["artifacts"].items():
            path = change / name
            if not path.is_file():
                missing.append(f"{phase}:{name}")
                continue
            if sha256_file(path) != meta["sha256"]:
                drift.append(f"{phase}:{name}")
    legacy = legacy_status(change)
    if legacy:
        drift.extend(f"legacy:{rel}" for rel in legacy["drift"])
        missing.extend(f"legacy:{rel}" for rel in legacy["missing"])
    return {
        "schema": "osw.state.verify.v1",
        "change": state["change"],
        "current": state["current"],
        "phases_passed": sorted(state["phases"]),
        "drift": drift,
        "missing": missing,
        "legacy": legacy,
        "ok": not drift and not missing,
    }


def show(change: Path) -> dict:
    state = load(change)
    rows = []
    for phase in PHASES:
        entry = state["phases"].get(phase)
        rows.append(
            {
                "phase": phase,
                "status": entry["status"] if entry else "pending",
                "owner": entry.get("owner", "") if entry else OWNERS[phase],
                "artifacts": sorted(entry["artifacts"]) if entry else REQUIRED[phase],
            }
        )
    return {
        "schema": "osw.state.show.v1",
        "change": state["change"],
        "current": state["current"],
        "rows": rows,
        "history": state["history"],
        "legacy": legacy_status(change),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw state", description="阶段状态机")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="初始化 state.json")
    p_init.add_argument("--change", required=True)
    p_init.add_argument("--force", action="store_true")

    p_adv = sub.add_parser("advance", help="推进到下一阶段")
    p_adv.add_argument("--change", required=True)
    p_adv.add_argument("--phase", required=True, choices=PHASES)
    p_adv.add_argument("--by", default="")
    p_adv.add_argument("--force", action="store_true")

    p_ver = sub.add_parser("verify", help="复算产物哈希（漂移检测）")
    p_ver.add_argument("--change", required=True)
    p_ver.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show", help="打印阶段表")
    p_show.add_argument("--change", required=True)
    p_show.add_argument("--json", action="store_true")

    p_freeze = sub.add_parser("freeze", help="旧 change 只读冻结（记录产物哈希）")
    p_freeze.add_argument("--change", required=True)
    p_freeze.add_argument("--reason", default="")

    args = parser.parse_args(argv)
    change = Path(args.change)

    try:
        if args.cmd == "init":
            state = init(change, force=args.force)
            print(f"✅ 初始化 {state['change']} → {state_path(change.resolve())}")
            return 0

        if args.cmd == "advance":
            state = advance(change, args.phase, by=args.by, force=args.force)
            entry = state["phases"][args.phase]
            print(
                f"✅ {state['change']} 推进到 {args.phase} "
                f"(owner={entry['owner']}, artifacts={', '.join(sorted(entry['artifacts']))})"
            )
            return 0

        if args.cmd == "verify":
            result = verify(change)
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                mark = "✅" if result["ok"] else "❌"
                print(f"{mark} state verify  current={result['current']}")
                if result["drift"]:
                    print(f"   漂移：{', '.join(result['drift'])}")
                if result["missing"]:
                    print(f"   缺失：{', '.join(result['missing'])}")
            return 0 if result["ok"] else 1

        if args.cmd == "freeze":
            payload = freeze(change, reason=args.reason)
            print(
                f"✅ {payload['change']} 已冻结（{len(payload['artifacts'])} 份产物）"
                f" → {legacy_path(change.resolve())}"
            )
            return 0

        result = show(change)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"change = {result['change']}   current = {result['current']}")
            for row in result["rows"]:
                mark = "✓" if row["status"] == "pass" else "·"
                print(f"  {mark} {row['phase']}  {row['owner']:<12} {', '.join(row['artifacts'])}")
        return 0
    except StateError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
