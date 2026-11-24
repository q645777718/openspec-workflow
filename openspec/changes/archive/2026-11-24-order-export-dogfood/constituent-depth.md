# 构成深度表 · order-export-dogfood

> 本 change 引入可执行参考实现，故不适用整表 N/A。

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | shallow | `export_csv` 为模块级契约，未接 HTTP | upgrade: 接入 HTTP/CLI 时补契约测试与错误码表 | | |
| L2 | 领域/业务逻辑 | deep | 筛选、投影、编码、容量门禁是主路径 | | evidence/test-results.md | OE-R1-1 / OE-R3-1 |
| L3 | 持久化 | N/A | 无持久化；纯内存输入输出 | | | |
| L4 | 身份/立场 | deep | PII 权限决定列是否输出 | | evidence/test-results.md | OE-R4-1 |
| L5 | 可观测/运维 | shallow | 审计只到函数级条目 | upgrade: 接入真实服务时补指标与日志脱敏 | | |
| L6 | 评价/样本 | deep | 19 个 unittest + 定向变异 | | evidence/test-results.md | OE-R6-1 / OE-R8-1 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design 候选方案节 | | | |
