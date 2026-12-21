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


# `.openspec.yaml:status` ⇒ 已走到的阶段（仅恢复用；archived = 终态已发布）
STATUS_TO_PHASE = {
    "aligned": "S1",
    "designed": "S3",
    "approved": "S4",
    "in-progress": "S5",
    "reviewed": "S5",
    "archived": "S6",
    "shipped": "S6",
}


def _to_phase(value) -> str | None:
    if not isinstance(value, str):
        return None
    v = value.strip()
    return v.upper() if v.upper() in PHASES else None


def _declared(change: Path):
    """从**被跟踪的** `.openspec.yaml` 读 (current, status)。

    为什么以它为权威：`.harness/state.json` 是运行期派生态（被 `.gitignore` 忽略），
    新 clone 必然缺失；把唯一可恢复的声明放进运行期目录，等于让状态机不可重建。
    """
    path = change / ".openspec.yaml"
    if not path.is_file():
        return None, None
    current = status = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if line.startswith("current:"):
            current = line.split(":", 1)[1].strip() or None
        elif line.startswith("status:"):
            status = line.split(":", 1)[1].strip().lower() or None
    return _to_phase(current), status


def recover(change: Path, *, force: bool = False) -> dict:
    """从仓库里**被跟踪的文件**重建 `state.json`（恢复，不是伪造进度）。

    证据优先级：`.openspec.yaml` 的 `current:` → `status:` 映射 → 产物存在性。
    只把「必需产物齐备」的连续前缀阶段标记为 recovered，并记录当前哈希；
    真实质量仍由 `osw check` / `osw verify` 重新审核，本命令不代替它们。
    """
    change = change.resolve()
    if state_path(change).exists() and not force:
        raise StateError(f"已初始化：{state_path(change)}（恢复重建请加 --force）")
    declared_current, declared_status = _declared(change)
    prefix = []
    for phase in PHASES:
        if missing_artifacts(change, phase):
            break
        prefix.append(phase)
    from_status = STATUS_TO_PHASE.get(declared_status or "")
    current = declared_current or from_status or (prefix[-1] if prefix else None)
    phases = {}
    for phase in prefix:
        phases[phase] = {
            "status": "recovered",
            "owner": "recover",
            "at": _now(),
            "artifacts": {name: {"sha256": sha256_file(change / name)}
                          for name in REQUIRED[phase]},
        }
    state = {
        "schema": SCHEMA,
        "change": change.name,
        "created_at": _now(),
        "updated_at": _now(),
        "current": current,
        "phases": phases,
        "history": [{"at": _now(), "event": "recover",
                      "by": "osw state init --recover",
                      "from": {"current": declared_current,
                               "status": declared_status}}],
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


def check_verdict_shape(data: dict) -> None:
    """verdict.json 顶层必须与 checks 明细自洽（防手改顶层绕过门禁）。

    verify.py 的生成规则（build_verdict）：verdict=pass ⇒ 每个检查都 pass；
    not_evaluated ⇒ 无 fail 但至少一项未评估；fail ⇒ 至少一项 fail。
    手改顶层（如 not_evaluated→pass 而明细仍是 not_evaluated）必然违反其中一条
    —— 在状态机入口就拒绝，而不是等 ship 事后对账。
    """
    verdict = data.get("verdict")
    rows = data.get("checks") or []
    failed = [c.get("id") for c in rows if c.get("status") == "fail"]
    pending = [c.get("id") for c in rows if c.get("status") == "not_evaluated"]
    if verdict == "pass":
        if failed:
            raise StateError(
                f"verdict=pass 但明细含 fail（{', '.join(failed)}）⇒ 顶层与明细不一致（疑似手改）")
        if pending:
            raise StateError(
                f"verdict=pass 但明细含 not_evaluated（{', '.join(pending)}）"
                "⇒ 顶层与明细不一致（疑似手改）；重新 osw verify 取得可信 verdict")
    elif verdict == "not_evaluated":
        if failed:
            raise StateError(
                f"verdict=not_evaluated 但明细含 fail（{', '.join(failed)}）⇒ 顶层与明细不一致")
    elif verdict == "fail":
        if not failed:
            raise StateError("verdict=fail 但明细无 fail ⇒ 顶层与明细不一致（疑似手改）")


def require_verdict_ok(change: Path) -> dict:
    """S5 的门槛与 ship 对齐：**失败的验收不得被记成已完成**。

    旧实现只查 verdict.json 存在（内容随意）⇒ 状态机可以把 verdict=fail 记成 S5 通过，
    再由 ship 报同一件事，两处口径不一。
    """
    path = change / "verdict.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StateError(f"S5 需要可解析的 verdict.json：{exc}")
    verdict = data.get("verdict")
    if verdict == "fail":
        raise StateError("S5 不得记录失败的验收（verdict=fail）：先修阻断项再 osw verify")
    if verdict not in ("pass", "not_evaluated"):
        raise StateError(f"verdict 非法：{verdict!r}（允许 pass / not_evaluated / fail）")
    check_verdict_shape(data)
    return data


def require_decisions_ok(change: Path, phase: str) -> None:
    """HITL 硬门禁：该阶段必需的人工决策必须已获批（fail closed）。

    **未初始化决策门禁（无 `.flow/decision-gate.json`）不再放行** —— 该阶段全部
    必需类型都算缺失。这是本 change 的核心语义：HITL 不是建议，是前置条件。

    只在**命令入口**调用（`osw state advance` / `osw run` / `osw ship`）；
    `advance()` 作为低层原语不内置门禁，以免测试夹具与批量迁移被误伤。
    绕过命令入口直接调库仍会在下一道门禁（`verify.py decision`）被抓住。
    """
    try:
        from wf.decision import DecisionGate
        from wf.decision.store import StoreCorrupt
    except ImportError as exc:  # 决策子系统不可用 ⇒ 不得静默放行
        raise StateError(
            f"{phase} 人工决策门禁不可用（无法导入 wf.decision：{exc}）\n"
            "  拒绝推进：静默放行会让 HITL 变成软门禁"
        ) from exc

    # 阶段键归一化：决策矩阵用 "0".."6"，osw 用 "S0".."S6"。
    # 不归一化会让 phase_requirements_for() 永远返回空 ⇒ 门禁静默失效。
    phase_key = str(phase)
    if phase_key[:1].upper() == "S":
        phase_key = phase_key[1:]

    try:
        verdict = DecisionGate(change).evaluate(phase=phase_key)
    except StoreCorrupt as exc:
        raise StateError(
            f"{phase} 人工决策记录已损坏或被篡改：{exc}\n"
            f"  拒绝推进：无法证明决策曾经真实获批\n"
            f"  补救：检查 {change / '.decisions'}，必要时重新裁决"
        ) from exc
    if verdict.mode == "unconfigured":
        # fail closed：未初始化不再放行。但只对该阶段**真有**必需类型才阻断——
        # S4 的 phase_requirements 为空，不应因无决策可做而被卡住。
        required = DecisionGate(change).policy.phase_requirements_for(phase_key)
        if not required:
            return
        raise StateError(
            f"{phase} 人工决策门禁未初始化（mode=unconfigured）\n"
            f"  未初始化不再放行：缺 {', '.join(required)}\n"
            f"  补救：python3 scripts/decision_ctl.py init --change-dir {change} "
            f"--host <host> --all-phase"
        )
    if verdict.ok:
        return

    problems = []
    if verdict.missing:
        problems.append("缺必需决策：" + ", ".join(verdict.missing))
    if verdict.pending:
        problems.append("待人工回答：" + ", ".join(
            str(p.get("decision_type")) for p in verdict.pending))
    if verdict.invalid:
        problems.append("失效决策：" + ", ".join(
            str(i.get("decision_type")) for i in verdict.invalid))
    raise StateError(
        f"{phase} 人工决策门禁未通过（mode={verdict.mode}）\n"
        f"  {'; '.join(problems) or '未知原因'}\n"
        f"  补救：python3 scripts/decision_ctl.py init --change-dir {change} "
        f"--host <host> --all-phase"
    )


def mark_shipped(change: Path) -> None:
    """发布后同步被跟踪声明：`.openspec.yaml` 写 `current: S6` / `status: archived`。

    为什么：`.harness/state.json` 被 .gitignore，新 clone 缺失；`verify.py` 的
    `_shipped` 以 `.openspec.yaml` 的 `current: S6` 为准。不写会让已发布
    change 在新 clone 复活为活动 change（gate-binding / decision 级联红）。
    """
    path = change / ".openspec.yaml"
    lines = (path.read_text(encoding="utf-8").splitlines()
             if path.is_file() else [f"name: {change.name}"])
    out: list[str] = []
    saw_status = saw_current = False
    for raw in lines:
        code = raw.split("#", 1)[0].strip()
        if code.startswith("status:"):
            out.append("status: archived")
            saw_status = True
        elif code.startswith("current:"):
            out.append("current: S6")
            saw_current = True
        else:
            out.append(raw)
    if not saw_status:
        out.append("status: archived")
    if not saw_current:
        out.append("current: S6")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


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
    if phase == "S5":
        require_verdict_ok(change)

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

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo", default="",
                        help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")

    p_init = sub.add_parser("init", parents=[common],
                            help="初始化 state.json（--recover 从被跟踪文件重建）")
    p_init.add_argument("--change", required=True)
    p_init.add_argument("--force", action="store_true")
    p_init.add_argument("--recover", action="store_true",
                        help="从 .openspec.yaml 与产物存在性重建（不新建空状态）")

    p_adv = sub.add_parser("advance", parents=[common], help="推进到下一阶段")
    p_adv.add_argument("--change", required=True)
    p_adv.add_argument("--phase", required=True, choices=PHASES)
    p_adv.add_argument("--by", default="")
    p_adv.add_argument("--force", action="store_true")

    p_ver = sub.add_parser("verify", parents=[common], help="复算产物哈希（漂移检测）")
    p_ver.add_argument("--change", required=True)
    p_ver.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show", parents=[common], help="打印阶段表")
    p_show.add_argument("--change", required=True)
    p_show.add_argument("--json", action="store_true")

    p_freeze = sub.add_parser("freeze", parents=[common], help="旧 change 只读冻结（记录产物哈希）")
    p_freeze.add_argument("--change", required=True)
    p_freeze.add_argument("--reason", default="")

    args = parser.parse_args(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import osw_repo

    try:
        repo = osw_repo.resolve_repo(getattr(args, "repo", ""))
        change = osw_repo.resolve_change(repo, args.change, required=False)
    except osw_repo.RepoError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    try:
        if args.cmd == "init":
            if args.recover:
                state = recover(change, force=args.force)
                print(
                    f"✅ 恢复 {state['change']} → current={state['current']} "
                    f"phases={','.join(sorted(state['phases'])) or '（无）'} "
                    f"→ {state_path(change.resolve())}"
                )
                print("   ⚠ 恢复只保证「产物齐备」，质量仍须 `osw check` / `osw verify` 重审")
                return 0
            state = init(change, force=args.force)
            print(f"✅ 初始化 {state['change']} → {state_path(change.resolve())}")
            return 0

        if args.cmd == "advance":
            # HITL 硬门禁：--force 也不能跳过决策（否则等于没有门禁）。
            require_decisions_ok(change, args.phase)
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
