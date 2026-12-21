# 执行契约: planner-astar-replan

**Change**: `planner-astar-replan`
**Status**: in-progress
**Owner**: —
**输入**: proposal.md、design.md、`specs/planner/spec.md`、`selection-matrix.md`
**范围权威**: `specs/planner/spec.md` R1–R7
**Blocked by（change 级）**: —
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief
**角色锁**：Phase 3 **禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行 / 并行约束：本流水线**不允许并行派发**；按 blocking edges 逐张推进。
- 垂直切片原则：每张票贯穿所需层，可独立 demo / verify。
- 单模块、无跨 seam 的 change：本 change 有 4 个 seam（见 design §4），但均在同一模块内，
  故 W0 以「事实→动作→A\*→建议」最薄链路代替跨模块 seam 验证。

## 1. W00 — 最薄端到端路径

- **Title**: 事实到建议路径的最小可运行链路
- **What it delivers**: `osw plan --change <name>` 打印一条从当前阶段到 S6 的动作路径，并给出下一步命令。
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `scripts/osw_plan.py`
  - `scripts/osw.py`
- **AS refs**: V-R2-1, V-R5-1
- **implementation notes**: 只实现最小字段与一条成功路径；不做功能扩展。
- **Acceptance criteria**:
  - [ ] `.venv/bin/python scripts/osw.py plan --change planner-astar-replan` 退出码 0 且打印路径
  - [ ] 路径末步为 `ship`
  - [ ] 证据（命令 + 输出）入台账

## 2. T01 — 事实提取

- **Title**: 从 change 真实状态提取事实集合
- **What it delivers**: `load_facts(change)` 返回 `state:*` / `artifact:*` / `checks:green` / `review=pass` / `verdict=pass` / `dod:*`。
- **Blocked by**: W00
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_plan.py`
- **AS refs**: V-R1-1, V-R1-2
- **implementation notes**: 空 DoD 不产生 `dod:declared`；提取过程只读。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_osw_plan.py -k "fresh_scaffold or red_check"` 全绿
  - [ ] 规划前后 `state.json` 哈希不变

## 3. T02 — 动作注册表

- **Title**: 按阶段自然序构建动作图并校验自定义注册表
- **What it delivers**: `build_actions` 输出 7 阶段交错的动作列表；`.osw/actions.json` 违规条目拒绝并指明字段。
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_plan.py`
- **AS refs**: V-R2-1, V-R2-2, V-R4-1, V-R4-2, V-R4-3
- **implementation notes**: 人写产物只对 human 阶段加入；S6 只由 ship 产生。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_osw_plan.py -k Custom` 全绿
  - [ ] `pre: []` 合法（不被判缺字段）

## 4. T03 — A\* 本体

- **Title**: 最优路径搜索与显式失败语义
- **What it delivers**: `astar` 返回最短路径；不可达 `None`；已达成 `[]`；超预算抛 `PlanError`。
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_plan.py`
- **AS refs**: V-R5-1, V-R5-2, V-R5-3
- **implementation notes**: 代价全 1；启发式 = 缺失目标事实数。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_osw_plan.py -k AstarUnit` 全绿
  - [ ] 预算耗尽抛 `PlanError` 而非返回 `None`

## 5. T04 — 形状选型

- **Title**: 按仓库形状选择唯一构建动作
- **What it delivers**: Python / Maven / Node / unknown 四种形状对应四条构建命令。
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_plan.py`
- **AS refs**: V-R3-1, V-R3-2
- **implementation notes**: Node 只认真有 `test` 脚本的 `package.json`。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_osw_plan.py -k Shape` 全绿
  - [ ] Maven 动作带 `-pl` 提示

## 6. T05 — 只读与确定性

- **Title**: 规划器零写入且输出确定
- **What it delivers**: 同状态两次规划逐字一致；`state.json` 哈希不变；无新文件。
- **Blocked by**: T03, T04
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L4（非功能）
- **落地文件集**:
  - `tests/test_osw_plan.py`
- **AS refs**: V-R6-1, V-R6-2
- **implementation notes**: 纯函数 + 无写入。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_osw_plan.py -k ReadOnly` 全绿

## 7. T06 — 接线与文档

- **Title**: `osw plan` 子命令透传
- **What it delivers**: `osw.py` 注册 `plan`（`add_help=False`），`--help` 不被父解析器吃掉。
- **Blocked by**: T05
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L1（对外契约）
- **落地文件集**:
  - `scripts/osw.py`
  - `README.md`
- **AS refs**: V-R7-1
- **implementation notes**: 三处接线：命令表 / 分派 / docstring 用法。
- **Acceptance criteria**:
  - [ ] `.venv/bin/python scripts/osw.py plan --help` 退出码 0
  - [ ] 既有子命令行为不变

## 8. T07 — 自证闭环

- **Title**: 用规划器走完 S2→S6
- **What it delivers**: 本 change 自身通过 S3 评审 / S4 检查 / S5 验收 / S6 发布。
- **Blocked by**: T06
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `openspec/changes/planner-astar-replan/**`
- **AS refs**: V-R2-1, V-R6-1
- **implementation notes**: 每步执行后重跑 `osw plan` 确认剩余路径变短。
- **Acceptance criteria**:
  - [ ] `verify.py all` 全绿
  - [ ] `pytest -q tests/` 全绿
