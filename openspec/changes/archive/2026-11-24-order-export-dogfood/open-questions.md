# Open Questions: order-export-dogfood

**Change**: `order-export-dogfood`
**Owner**: product-manager

> 状态域：open | answered | deferred | rejected

| ID | 问题 | 为什么重要 | 阻塞哪个门禁 | Owner | 截止 | 状态 | 结论 |
|----|------|------------|--------------|-------|------|------|------|
| OQ1 | 导出范围是当前筛选还是勾选行/整表？ | 决定 API 语义与对账方式 | G0 | PM | 2026-11-20 | answered | 当前筛选结果；与列表同一 filter DSL（clarify Q1 / D2） |
| OQ2 | 10 万行 / 30 秒是否为硬成功标准？ | 决定同步流式是否可行 | G0 | PM | 2026-11-20 | answered | 是；超额拒绝（clarify Q2 / D3） |
| OQ3 | 哪些字段需 PII 权限？ | 决定列省略策略与审计 | G0 | PM+Sec | 2026-11-20 | answered | 手机号+地址；权限 `order:export:pii`（clarify Q3 / D4） |
| OQ4 | 同步流式还是后台任务？ | 架构与运维成本分叉 | G2 | Arch | 2026-11-21 | answered | 同步流式 A；见 ADR-0001 |
| OQ5 | 是否需要导出进度百分比 UI？ | 影响前端复杂度 | 无（非门禁） | PM | 2026-12-01 | deferred | 首版仅浏览器下载进度；百分比 UI 留待用量反馈 |
| OQ6 | 是否支持用户自定义列集？ | 扩大范围与测试面 | 无 | PM | 2026-11-21 | rejected | 首版固定列集；自定义列属范围外 |
