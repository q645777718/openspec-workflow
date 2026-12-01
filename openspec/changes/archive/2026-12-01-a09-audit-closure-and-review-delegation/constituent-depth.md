# 构成深度表: a09-audit-closure-and-review-delegation

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade: | 证据落点 | VM/DoD 映射 |
|-------|------|------|------|----------|----------|-------------|
| L1 | 对外契约 | deep | decision/verify CLI 契约 | | `tests/test_unified_decision.py` | A09-1 |
| L2 | 领域/业务逻辑 | N/A | 无独立领域模型 | | | |
| L3 | 持久化 | shallow | 文件存储迁移 | 触发：扩展并发写入时升级为 deep | | |
| L4 | 身份/立场 | deep | 身份验证边界 | | `eval/intent/runner/identity_verifier.py` | A09-4 |
| L5 | 可观测/运维 | N/A | 无新增指标 | | | |
| L6 | 评价/样本 | deep | A09 验收样本 | | `acceptance-samples.md` | A09-3 |
| L7 | 架构加深 | N/A | 正交 | | | |
