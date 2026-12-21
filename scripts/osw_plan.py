#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw plan —— 目标驱动规划器（A* + 每步重规划）

把 embabel-agent 的差异化内核（动作 = 类型化前置/后置条件；规划器在动作图上做 A*；
每完成一步就重规划 / OODA）以**轻量只读**的方式移植进 osw：

- 事实（facts）：从 change 的真实状态提取——``state:S3``、``artifact:review.md``、
  ``checks:green``、``review=pass``、``verdict=pass``、``dod:D1``……
- 动作（actions）：``id`` + ``pre`` + ``post`` + ``cmd`` + ``kind``。内置动作由状态机
  与命令面推导；**仓库形状**（Maven / Node / Python）决定构建类动作的选型；
  目标仓 ``.osw/actions.json`` 可注册自定义动作——业务接入即加条目，不改 osw 代码。
- 规划：A* 从当前事实到目标（默认 ``{state:S6}``，``--goal`` 可附加），代价全 1，
  启发式 = 缺失目标事实数（每个动作至少新增 1 事实 ⇒ 可采纳）。
  **每执行一步后重新调用本命令即重规划。**

边界（见 change design.md）：规划器**只读**——不改状态机、不写任何文件；
状态机仍是唯一执法者，规划器只负责"想"。它错了最多是建议差，门禁不会被绕过。
"""

from __future__ import annotations

import argparse
import heapq
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_repo  # noqa: E402
import osw_state as S  # noqa: E402

MAX_EXPANSIONS = 20000
DOD_HEAD = "Definition of Done"
DONE_GOAL = "state:S6"

# 仓库形状 → 构建动作的命令；unknown 兜底为 osw 自己的 check（永远可跑）
BUILD_CMDS = {
    "python": "osw check --profile core --out {checks}",
    "maven": "mvn -q test",
    "node": "npm test",
}
BUILD_NOTES = {
    "maven": "多模块仓用 -pl <module> -am 限定，避免全量编译超时",
    "node": "按 package.json 的 test 脚本执行",
}


class PlanError(RuntimeError):
    """注册表非法 / 规划预算耗尽等前置失败。"""


# ---------------------------------------------------------------- facts
def _dod_rows(plan_text: str) -> list[str]:
    """plan.md 的 DoD 条目 id 列表（跳过表头与分隔行）。"""
    in_dod = False
    ids: list[str] = []
    for raw in plan_text.splitlines():
        line = raw.strip()
        if line.startswith("#"):
            in_dod = DOD_HEAD in line
            continue
        if not in_dod or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2 or all(set(c) <= set("-: ") for c in cells):
            continue
        if cells[0].lower() in ("id", "#", ""):
            continue
        ids.append(cells[0])
    return ids


def load_facts(change: Path) -> set[str]:
    """从 change 的真实状态提取事实集合（只读）。"""
    state = S.load(change)
    facts = {f"state:{state.get('current')}"}
    for arts in S.REQUIRED.values():
        for name in arts:
            if (change / name).is_file():
                facts.add(f"artifact:{name}")

    checks = _read_json(change / "checks.json")
    rows = (checks or {}).get("checks") or []
    if rows and all(c.get("status") == "pass" for c in rows):
        facts.add("checks:green")

    review = change / "review.md"
    if review.is_file() and "**结论**：`pass`" in review.read_text(encoding="utf-8"):
        facts.add("review=pass")

    if (_read_json(change / "verdict.json") or {}).get("verdict") == "pass":
        facts.add("verdict=pass")

    plan = change / "plan.md"
    if plan.is_file():
        rows = _dod_rows(plan.read_text(encoding="utf-8"))
        facts.update(f"dod:{rid}" for rid in rows)
        if rows:
            facts.add("dod:declared")
    return facts


def _read_json(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None


# ---------------------------------------------------------------- shape
def detect_shape(repo: Path) -> list[str]:
    """仓库形状检测：决定构建类动作的**选型**（可多选，按特异性排序）。

    Python 信号最强（`requirements-dev.txt` / `pyproject.toml` / 带 .py 的 `tests/`）；
    Node 只认**真有 test 脚本**的 `package.json`（本仓的 package.json 只有 verify 脚本，
    判成 node 会得出 `npm test` 这种必错命令）。
    """
    shapes: list[str] = []
    tests = repo / "tests"
    if ((repo / "pyproject.toml").is_file() or (repo / "requirements-dev.txt").is_file()
            or (repo / "setup.py").is_file()
            or (tests.is_dir() and any(tests.glob("*.py")))):
        shapes.append("python")
    if ((repo / "pom.xml").is_file() or (repo / "build.gradle.kts").is_file()
            or (repo / "build.gradle").is_file()):
        shapes.append("maven")
    pkg = _read_json(repo / "package.json")
    if pkg and "test" in (pkg.get("scripts") or {}):
        shapes.append("node")
    return shapes or ["unknown"]


def load_custom_actions(repo: Path) -> tuple[list[dict], list[str]]:
    """加载目标仓 ``.osw/actions.json`` 自定义动作；违规条目拒绝并指明字段。"""
    path = repo / ".osw" / "actions.json"
    if not path.is_file():
        return [], []
    data = _read_json(path)
    if data is None:
        return [], [f"{path}: 不是合法 JSON 对象"]
    entries = data.get("actions")
    if not isinstance(entries, list):
        return [], [f"{path}: 顶层必须有 actions 数组"]

    problems: list[str] = []
    actions: list[dict] = []
    seen: set[str] = set()
    for i, entry in enumerate(entries):
        where = f"{path}#actions[{i}]"
        if not isinstance(entry, dict):
            problems.append(f"{where}: 必须是对象")
            continue
        missing = [k for k in ("id", "pre", "post", "cmd") if k not in entry]
        if missing:
            problems.append(f"{where}: 缺字段 {', '.join(missing)}")
            continue
        if not isinstance(entry["id"], str) or not entry["id"].strip():
            problems.append(f"{where}: id 必须是非空字符串")
            continue
        if entry["id"] in seen:
            problems.append(f"{where}: id 重复 {entry['id']!r}")
            continue
        if not isinstance(entry["cmd"], str) or not entry["cmd"].strip():
            problems.append(f"{where}: cmd 必须是非空字符串")
            continue
        if not (isinstance(entry["pre"], list) and isinstance(entry["post"], list)):
            problems.append(f"{where}: pre/post 必须是字符串数组")
            continue
        if not all(isinstance(x, str) for x in entry["pre"] + entry["post"]):
            problems.append(f"{where}: pre/post 只能包含字符串")
            continue
        kind = entry.get("kind", "tool")
        if kind not in ("tool", "human"):
            problems.append(f"{where}: kind 非法 {kind!r}（tool/human）")
            continue
        seen.add(entry["id"])
        actions.append({"id": f"custom:{entry['id']}", "kind": kind,
                        "pre": frozenset(entry["pre"]), "post": frozenset(entry["post"]),
                        "cmd": entry["cmd"]})
    return actions, problems


# ---------------------------------------------------------------- actions
def build_actions(change: Path, repo: Path, facts: set[str]) -> list[dict]:
    """内置动作（按**阶段自然序**排列）+ 形状选型 + 自定义动作。

    顺序即 A* 的 tie-break：同一代价下先入堆先出。若不按阶段序排列，S0 起步的
    change 会先得到「写 review.md」这种跳到最后阶段的建议——规划对了，但不可执行。
    """
    current = S.load(change).get("current")
    phases = S.PHASES
    start = 0 if current is None else phases.index(current) + 1
    shape = detect_shape(repo)[0]
    acts: list[dict] = []

    for idx in range(start, len(phases)):
        phase = phases[idx]

        # 1) 该阶段的**人写**产物（缺才加入；tool 产物不给人工旁路）
        if S.OWNERS.get(phase) == "human":
            for art in S.REQUIRED[phase]:
                if f"artifact:{art}" not in facts:
                    acts.append({"id": f"write:{art}", "kind": "human", "pre": frozenset(),
                                 "post": frozenset({f"artifact:{art}"}),
                                 "cmd": f"写 {change / art}"})

        # 2) 该阶段内的门禁动作
        if phase == "S1" and "dod:declared" not in facts:
            acts.append({"id": "write-dod", "kind": "human",
                         "pre": frozenset({"artifact:plan.md"}),
                         "post": frozenset({"dod:declared"}),
                         "cmd": f"填 {change / 'plan.md'} 的 DoD 表（每条 Given/When/Then/验证命令）"})
        elif phase == "S3":
            acts.append({"id": "cold-review", "kind": "tool",
                         "pre": frozenset({"dod:declared", "artifact:plan.md"}),
                         "post": frozenset({"review=pass", "artifact:review.md"}),
                         "cmd": f"osw review check --change {change.name}"})
        elif phase == "S4":
            # 形状选型：同一时点只有一种构建动作进注册表 ⇒ 计划随架构选型而变
            built = {"id": f"{shape}-verify", "kind": "tool", "pre": frozenset(),
                     "post": frozenset({"checks:green", "artifact:checks.json"}),
                     "cmd": BUILD_CMDS.get(shape, BUILD_CMDS["python"]).format(
                         checks=change / "checks.json")}
            if shape in BUILD_NOTES:
                built["note"] = BUILD_NOTES[shape]
            acts.append(built)
        elif phase == "S5":
            acts.append({"id": "cold-verify", "kind": "tool",
                         "pre": frozenset({"checks:green", "review=pass"}),
                         "post": frozenset({"verdict=pass", "artifact:verdict.json"}),
                         "cmd": f"osw verify --change {change.name} "
                                f"--out {change / 'verdict.json'}"})
        elif phase == "S6":
            # S6 只能由 ship 产生（ship 自带哈希对账），不另造 advance 边
            acts.append({"id": "ship", "kind": "tool",
                         "pre": frozenset({"state:S5", "verdict=pass"}),
                         "post": frozenset({"state:S6", "artifact:MANIFEST.json"}),
                         "cmd": f"osw ship --change {change.name}"})
            continue

        # 3) 推进到该阶段（前置 = 上一阶段状态 + 本阶段产物）
        prev = current if idx == start else phases[idx - 1]
        pre = {f"state:{prev}"} | {f"artifact:{a}" for a in S.REQUIRED[phase]}
        acts.append({"id": f"advance:{phase}", "kind": "tool", "pre": frozenset(pre),
                     "post": frozenset({f"state:{phase}"}),
                     "cmd": f"osw state advance --change {change.name} --phase {phase}"})

    custom, problems = load_custom_actions(repo)
    if problems:
        raise PlanError("自定义动作注册表非法：\n  " + "\n  ".join(problems))
    acts.extend(custom)
    return acts


# ---------------------------------------------------------------- A*
def astar(start: set[str], goal: set[str], actions: list[dict]) -> list[dict] | None:
    """标准 A*：代价全 1；启发式 = 缺失目标事实数（每个动作至少新增 1 事实 ⇒ 可采纳）。

    返回 ``None`` 表示不可达；``[]`` 表示起始事实已满足目标。
    """
    start_f = frozenset(start)
    goal_f = frozenset(goal)
    if goal_f <= start_f:
        return []
    tie = itertools.count()
    best: dict[frozenset, int] = {start_f: 0}
    heap: list[tuple[int, int, int, frozenset, list[dict]]] = [
        (len(goal_f - start_f), 0, next(tie), start_f, [])
    ]
    expanded = 0
    while heap:
        _f, g, _t, facts, path = heapq.heappop(heap)
        if goal_f <= facts:
            return path
        if g > best.get(facts, 10**9):
            continue
        expanded += 1
        if expanded > MAX_EXPANSIONS:
            raise PlanError(f"规划超出预算（{MAX_EXPANSIONS} 次扩展）——动作图过密，检查注册表")
        for act in actions:
            if not act["pre"] <= facts:
                continue
            nf = facts | act["post"]
            ng = g + 1
            if ng < best.get(nf, 10**9):
                best[nf] = ng
                heapq.heappush(heap, (ng + len(goal_f - nf), ng, next(tie), nf, path + [act]))
    return None


def plan(change: Path, repo: Path, goal_extra: list[str]) -> dict:
    facts = load_facts(change)
    actions = build_actions(change, repo, facts)
    goal = {DONE_GOAL} | set(goal_extra)
    path = astar(facts, goal, actions)
    return {
        "change": change.name,
        "facts": sorted(facts),
        "goal": sorted(goal),
        "shape": detect_shape(repo),
        "actions_available": [a["id"] for a in actions],
        "path": path,
        "reached": path is not None,
        "unreachable": [] if path is not None else sorted(goal - facts),
    }


def _jsonable(result: dict) -> dict:
    raw = result["path"] or []
    steps = [{k: (sorted(v) if isinstance(v, frozenset) else v) for k, v in step.items()}
             for step in raw]
    return {**result, "path": steps, "next": steps[0] if steps else None, "steps": len(steps)}


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="osw plan", description="目标驱动规划器（A* + 每步重规划；只读，不改状态）")
    parser.add_argument("--change", required=True, help="change 名 / 相对仓路径 / 绝对路径")
    parser.add_argument("--repo", default="",
                        help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")
    parser.add_argument("--goal", default="",
                        help="附加目标事实（逗号分隔，如 state:S6,evidence:kafka）")
    parser.add_argument("--json", action="store_true", help="只输出 JSON")
    args = parser.parse_args(argv)

    try:
        repo = osw_repo.resolve_repo(args.repo)
        change = osw_repo.resolve_change(repo, args.change)
        result = plan(change, repo, [g.strip() for g in args.goal.split(",") if g.strip()])
    except (S.StateError, osw_repo.RepoError, PlanError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(_jsonable(result), ensure_ascii=False, indent=2))
        return 0 if result["reached"] else 2

    steps = result["path"] or []
    print(f"🧭 规划 {change.name}（形状={','.join(result['shape'])}）"
          f"  事实 {len(result['facts'])} 项 / 动作 {len(result['actions_available'])} 个")
    if not result["reached"]:
        print(f"⏭ 目标不可达：缺失事实 {', '.join(result['unreachable'])}", file=sys.stderr)
        print("   没有任何动作能产生它——检查 .osw/actions.json 或调整 --goal", file=sys.stderr)
        return 2
    if not steps:
        print("✅ 目标已达：无需动作")
        return 0
    for i, step in enumerate(steps, 1):
        icon = "🤖" if step["kind"] == "tool" else "🫱"
        print(f"  {i:>2}. {icon} {step['id']:<16} → {step['cmd']}")
        if step.get("note"):
            print(f"      ⚠ {step['note']}")
    print(f"▶ 下一步：{steps[0]['cmd']}")
    print("   （执行完这一步后重新运行 osw plan —— 每步重规划）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
