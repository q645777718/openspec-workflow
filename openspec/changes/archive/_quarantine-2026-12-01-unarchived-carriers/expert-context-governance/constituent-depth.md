# 构成深度表: expert-context-governance

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | worker protocol context 字段与 provenance 形状 | | protocol/worker 测试 + E2E | V1-R1-1, V1-R9-1 |
| L2 | 领域/业务逻辑 | deep | 四策略、handoff 完整性、权限/污染/预算 | | context governance 单元/集成测试 | V1-R2-1..V1-R8-1 |
| L3 | 持久化 | deep | session 记录、自哈希、0600、私有目录 | | session 单元/损坏测试 | V1-R5-2 |
| L4 | 身份/立场 | deep | task/owner/version/input/gate 五项校验 | | 错配/损坏拒绝测试 | V1-R5-2 |
| L5 | 可观测/运维 | deep | provenance/audit 关联 | | candidate provenance + verify | V1-R7-1 |
| L6 | 评价/样本 | deep | 等价类/正反样本/真实多 Agent | | acceptance-samples + E2E | V1-R9-1 |
| L7 | 架构加深（可选链接） | N/A | 正交；见 design 结构影响面 | | | |
