# 构成深度表: workflow-final-hardening-and-acceptance

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A
- **理由**: 修复跨 8 个模块的默认接线与校验语义，需逐层核对
- **触发条件**: —

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | verify 退出码/JSON 与 strategy_for 属对外契约 | — | evidence/negative-test-results.json | FHC-R2-1/FHC-R9-1 |
| L2 | 领域/业务逻辑 | deep | 能力优先级、成本结算、复用判定 | — | evidence/reuse-verification-results.json | FHC-R1-1/FHC-R5-1 |
| L3 | 持久化 | deep | 账本 keyset、audit 链、evidence 索引 | — | evidence/cost-governance-results.json | FHC-R3-1/FHC-R4-1 |
| L4 | 身份/立场 | deep | 审批 trust 与防重放 | — | evidence/host-interaction-results.json | FHC-R8-1/FHC-R8-2 |
| L5 | 可观测/运维 | deep | run 五态与恢复幂等 | — | evidence/fault-recovery-results.json | FHC-R2-3/FHC-R12-1 |
| L6 | 评价/样本 | deep | FH01—FH12 正反样本与回归 | — | evidence/test-results.md | FHC-R10-1/FHC-R14-1 |
| L7 | 架构加深（可选链接） | N/A | 本 change 不改变架构形态，正交：见 design 候选 A | — | — | — |
