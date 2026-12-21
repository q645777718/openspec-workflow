# Architecture Fitness: planner-astar-replan

**Change**: `planner-astar-replan`
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。
**分级**: 默认 advisory；`verify.py architecture-fitness --strict` 升 FAIL。

> 高优先级 QAS 的 fitness **必须**是「命令 + 阈值/断言」；禁止「人工对照 / 人工检查」冒充。
> 证据摘要须指向 `evidence/` / `PASS=` / 文件路径等可复跑落点，不得手写玩具串。

## 1. 架构约束

| 约束 ID | 约束 | 来源 | 命令 | 频率 |
|---------|------|------|------|------|
| C1 | 规划器零写入（不改状态机、不创建文件） | design §3 / ADR-0001 | `` `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` `` | 每次改动 `osw_plan.py` |
| C2 | 规划器输出确定（同状态逐字一致） | design §8 QAS-3 | `` `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` `` | 每次改动 `osw_plan.py` |
| C3 | 既有子命令行为与退出码不变 | execution-contract §兼容性 | `` `.venv/bin/python -m pytest -q tests/` `` | 每次提交前 |
| C4 | 动作注册表按阶段自然序（tie-break 可执行） | design §7 候选 A | `` `pytest -q tests/test_osw_plan.py -k fresh_scaffold_has_path` `` | 每次改动 `build_actions` |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 可组合性 | `` `pytest -q tests/test_osw_plan.py -k custom_action_enters_plan` `` | 每次改动注册表 schema；断言自定义动作进入路径且前置先满足 | design §8 QAS-1 |
| QAS-2 不可绕过 | `` `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` `` | 每次改动规划器；断言状态哈希不变 | design §8 QAS-2 |
| QAS-3 确定性 | `` `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` `` | 每次改动规划器；断言两次 stdout 完全相等 | design §8 QAS-3 |
| QAS-4 可诊断性 | `` `pytest -q tests/test_osw_plan.py -k unreachable_goal_reports_missing_fact` `` | 每次改动失败路径；断言退出码 2 且 stderr 含事实名 | design §8 QAS-4 |
| QAS-5 有界性 | `` `pytest -q tests/test_osw_plan.py -k budget_exceeded_is_explicit` `` | 每次改动 A\*；断言超预算抛 `PlanError` | design §8 QAS-5 |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 事实提取 | 是 | `` `rg -n "def load_facts" scripts/` `` | 1 处定义，仅被 `plan()` 调用 | — |
| S2 动作注册表 | 是 | `` `rg -n "def build_actions\|def load_custom_actions" scripts/` `` | 2 处定义，无外部调用方 | — |
| S3 A\* 本体 | 是 | `` `rg -n "def astar" scripts/` `` | 1 处定义，纯函数 | — |
| S4 形状选型 | 是 | `` `rg -n "def detect_shape" scripts/` `` | 1 处定义，仅被 `build_actions` / `plan` 调用 | — |

> **外查触发依据** → `selection-matrix` §0 ③（不在此复制选型正文）。

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| ADR-0001 规划器只读 | 是 | 有 | 有 | `docs/adr/0001-planner-readonly.md` |

## 整表 N/A

- [ ] 本 change 适用整表 N/A
- **理由**：不适用——本 change 有 5 条高优 QAS 与 4 个 Seam
- **触发条件**：—
