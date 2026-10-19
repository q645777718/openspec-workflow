# Execution Contract 模板（复制到 `openspec/changes/<name>/execution-contract.md` 后改写）

**Change**: `<name>`
**Status**: designed
**Owner**: （Phase 3 执行专家 slug，或文档票用 —）
**输入**: proposal.md、design.md、规约、acceptance-samples.md
**范围权威**: Phase 0 对齐记录
**Blocked by（change 级）**: …

## 0. 切片说明

- 串行 / 并行约束：本流水线**不允许并行派发**；按 blocking edges 逐张推进。
- 垂直切片原则：每张票贯穿所需层，可独立 demo / verify。
- **W0 优先**：跨 seam / 新基础设施 / 跨进程契约 change，W0 走通骨架必须先于所有功能票。
- 禁止水平切片（先写所有表 / 所有接口 / 所有测试）。

## 1. W0 — Walking Skeleton / Viability Spike

- **Title**: 最薄端到端路径
- **What it delivers**: 入口 → 核心 → 存储/消息 → 出口的最小可运行链路；验证架构假设。
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: …
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `path/…`
- **implementation notes**: 只实现最小字段与一条成功路径；不做功能扩展。
- **Acceptance criteria**:
  - [ ] AS「走通骨架」verify 全绿
  - [ ] 失败时回 Phase 1 修改架构决策
  - [ ] 证据（命令 + 输出）入台账

> 单模块、无跨 seam 的 change：可省略 W0，但必须在切片说明写“W0 N/A + 理由”。

## 2. T01 — `<capability-or-slice>`

- **Title**: …
- **What it delivers**: …
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `engineering-…` 或 —
- **attempt**: 0
- **DoD 层**: L1 | L2 | L3   ← 跨进程/MQ/UI 默认 L3；仅静态可 L1
- **落地文件集**:
  - `path/…`
- **implementation notes**: （待 Phase 3）
- **Acceptance criteria**:
  - [ ] `<PREFIX>-R…` …
  - [ ] 边界类适用行有 AS 双向样本可复造
  - [ ] 对应 QAS 的 fitness check 已执行（或 N/A + 理由）

## 3. T0N — …（按需增删）

（同上字段）

## 4. 闭环门闩 ticket（跨 seam / 跨进程必填；可与末张票合并）

- **Title**: 主路径全链路签字
- **What it delivers**: 契约/AS 声明的闭环过线；证据入台账
- **Blocked by**: 前置实现票
- **Status**: ready-for-agent
- **执行者**: …
- **attempt**: 0
- **DoD 层**: L3（典型）
- **Acceptance criteria**:
  - [ ] AS「闭环门闩」verify 全绿
  - [ ] 可证伪证据（命令+输出）
  - [ ] Non-Goals 未误完成

> 无跨 seam：可省略本张独立票，但须在集成节写明「闭环 N/A」与理由。

## 5. 集成与验收

- [ ] W0 先于功能票完成（或 N/A + 理由）
- [ ] 闭环门闩入台账（或显式 N/A）
- [ ] Non-Goals 未误完成
- [ ] 边界类 R↔E 差集为空
- [ ] 每个高优先级 QAS 有 fitness check 或 N/A + 理由
- [ ] **Pass-state**：每张 done 票有命令+输出
- [ ] **Maker ≠ Checker**：未自填 verified
- [ ] **WIP=1**：至多一张 in-progress

### Phase 4 习惯（注释）

同类 Standards/Spec/Architecture 问题累计可晋升为 lint/脚本/门禁；晋升可另开 change。
