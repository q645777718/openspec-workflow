# Execution Contract: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`
**Status**: implementing
**Owner**: engineering-backend-architect
**输入**: proposal.md、design.md、规约、acceptance-samples.md
**范围权威**: Phase 0 对齐记录
**Blocked by（change 级）**: —
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief
**角色锁**：Phase 3 **禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行：按 blocking edges 逐张推进；不允许并行派发。
- **W0 N/A + 理由**：无新跨进程基础设施；W0 为控制面通跑探针，已并入 T-h1 / T-replay。
- 本 change **无源码实现票**；票为证据与门禁通跑。

> implement-trace N/A: 无源码实现票三动作路径；切片为复跑既有脚本并落证据。

## 1. T-design — 设计齐套

- **Title**: 规约与验收齐套
- **What it delivers**: spec / AS / 契约 / 深度与落地 N/A
- **Blocked by**: —
- **Status**: done
- **执行者**: engineering-software-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**: change 根设计与规约产物（不含主线源码）
- **AS refs**: AS-E2E-2
- **Acceptance criteria**:
  - [x] AS-E2E-2 形状核对通过

## 2. T-qc — 方案质检

- **Title**: Phase 2 质检
- **Blocked by**: T-design
- **Status**: done
- **执行者**: project-manager-senior
- **attempt**: 1
- **DoD 层**: L1
- **AS refs**: AS-E2E-1, AS-E2E-2
- **落地文件集**: qc-report.md

## 3. T-h1 — 决策门禁再确认

- **Title**: 实现/复跑前 H1 再确认
- **Blocked by**: T-qc
- **Status**: done
- **执行者**: —
- **attempt**: 1
- **DoD 层**: L1
- **AS refs**: AS-H1-1, AS-H1-2, AS-H1-3, AS-HOST-1
- **落地文件集**: 决策库记录 + evidence

## 4. T-replay — 复跑证据

- **Title**: 复跑既有脚本并落证据
- **Blocked by**: T-h1
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **AS refs**: AS-E2E-1, AS-REUSE-1
- **落地文件集**: evidence/

## 5. T-review — 审查

- **Title**: Phase 4 三轴审查
- **Blocked by**: T-replay
- **Status**: ready-for-agent
- **执行者**: engineering-code-reviewer
- **attempt**: 0
- **DoD 层**: L1
- **AS refs**: AS-E2E-1
- **落地文件集**: review-report.md

## 6. T-archive — 归档

- **Title**: Phase 5 归档
- **Blocked by**: T-review
- **Status**: ready-for-agent
- **执行者**: engineering-technical-writer
- **attempt**: 0
- **DoD 层**: L1
- **AS refs**: AS-E2E-1
- **落地文件集**: archive-report.md / sync-report.md

## DoD

- [ ] G0–G5 可复跑
- [ ] Phase3 前 H1 真实批准
- [ ] 无新增可执行程序、无默认主线修改
