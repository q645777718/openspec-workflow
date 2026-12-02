# 构成深度表: approval-gate-bootstrap

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | shallow | 新增 bootstrap 子命令，接口仍在演进 | upgrade: 当 CLI 被外部脚本稳定消费时 | | |
| L2 | 领域/业务逻辑 | deep | 宿主检测/bootstrap 状态机/通道三态 | | `tests/test_intent_gate.py` | V1-R1-1 / V2-R2-1 / V3-R3-1 |
| L3 | 持久化 | shallow | JSON profile 单文件 | upgrade: 当需要并发写/事务/迁移时 | | |
| L4 | 身份/立场 | deep | HMAC/command 验证、nonce 防重放、reviewer≠runner | | `tests/test_identity_verifier.py` | V4-R4-1 |
| L5 | 可观测/运维 | shallow | profile/decision ledger | upgrade: 当需要集中审计/指标时 | | |
| L6 | 评价/样本 | shallow | 宿主矩阵与回归测试 | upgrade: 当覆盖率/变异要求提升时 | | |
| L7 | 架构加深（可选链接） | N/A | 正交：无 DEEPENING 深模块议题 | | | |
