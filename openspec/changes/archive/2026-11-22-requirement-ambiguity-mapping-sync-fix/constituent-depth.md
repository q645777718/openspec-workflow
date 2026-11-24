# 构成深度表: requirement-ambiguity-mapping-sync-fix

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A
- **理由**：不适用——收口改共享规约分级与量具样本，须逐层裁决
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | INDEX/status 是下游可读契约 | | INDEX + 共享 spec | SF-R1/R2 |
| L2 | 领域/业务逻辑 | deep | VM 分级与 DoD 语义 | | 共享 spec VM/DoD | SF-R2/R6 |
| L3 | 持久化 | N/A | 无 DDL | | | |
| L4 | 身份/立场 | N/A | 无 | | | |
| L5 | 可观测/运维 | deep | copies 双路径 + 证据命令 | | invariants + evidence | SF-R5 |
| L6 | 评价/样本 | deep | 三坏样本自证 | | selftest | SF-R3 |
| L7 | 架构加深（可选链接） | N/A | 无 DEEPENING | | | |
