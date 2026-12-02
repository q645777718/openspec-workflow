# 构成深度表: unified-human-decision-orchestration

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A
- **理由**: 引入新可执行行为，需填表
- **触发条件**: —

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | 决策请求/响应协议是跨宿主契约 | — | evidence/implementation-summary.md | V4-R4-1 |
| L2 | 领域/业务逻辑 | deep | 判级/去重/合并/状态机 | — | evidence/implementation-summary.md | V3-R3-1/2 |
| L3 | 持久化 | deep | 签名 + 哈希链证据 | — | evidence/negative-test-results.json | V7-R7-1 |
| L4 | 身份/立场 | deep | 信任来源与 L3 限制 | — | evidence/negative-test-results.json | V7-R7-1 |
| L5 | 可观测/运维 | deep | 事件链/审计/恢复 | — | evidence/main-wiring-proof.md | V5-R5-1 |
| L6 | 评价/样本 | deep | 14 条验收 + 20 类矩阵 | — | evidence/acceptance-report.md | V8-R8-1 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design DEEPENING | — | — | — |
