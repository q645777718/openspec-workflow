# 构成深度表: acceptance-gap-closure

> **权威**：本文件（design 仅摘要并链接）。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | shallow | 事件契约仅本切片使用，未对外发布 | upgrade: 接入外部生产者时补 schema 注册与兼容测试 | — | — |
| L2 | 领域/业务逻辑 | deep | 幂等与版本单调是核心业务不变量 | — | `evidence/java/integration-tests.txt` | AS-JIE-3 / JIE-R3-1 |
| L3 | 持久化 | deep | 事务、唯一约束、跨重启持久化 | — | `evidence/java/restart-tests.txt` | AS-JIE-4 |
| L4 | 身份/立场 | N/A | 示例无认证/角色 | — | — | — |
| L5 | 可观测/运维 | shallow | 审计表是最小可观测，无指标/追踪 | upgrade: 接入生产时补指标与追踪 | — | — |
| L6 | 评价/样本 | deep | 意图评测与声明对账是本 change 的验收核心 | — | `eval/intent/` + `evidence/gates/test-evidence.txt` | AS-IBE-1 / AS-TER-1 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design DEEPENING/候选节 | — | — | — |
