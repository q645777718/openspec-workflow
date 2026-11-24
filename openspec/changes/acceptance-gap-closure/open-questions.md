# Open Questions: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Owner**: `product-manager`

> 未决问题台账。状态域：open | answered | deferred | rejected

| ID | 问题 | 为什么重要 | 阻塞哪个门禁 | Owner | 截止 | 状态 | 结论 |
|----|------|------------|--------------|-------|------|------|------|
| OQ1 | 人工签核人姓名未记录 | 报告要求注明人工评审人 | 无（不阻塞 G2/G3；影响最终验收措辞） | 用户 | 2026-11-25 | open | 待用户签核时补名 |
| OQ2 | 服务端/BFF 的真实 P95 与 OpenAPI 契约未验证 | 声明若被读作已验证会误导 | 无（已标 planned/N/A） | testing-lead | 接入 HTTP 层时 | deferred | 需真实部署环境 |
| OQ3 | 归档 change 的门禁基准哈希在勘误后不重算 | 归档不可变；重算会改写历史 | 无（归档不在活动门禁范围） | 主 Agent | — | answered | 归档保持原样，勘误另存 |
| OQ4 | 嵌入式 Kafka 若在 JDK 21 启动失败的回退方案 | 影响 REQ-4 可完成性 | G3 | backend | 2026-12-01 | open | 回退本地 KRaft 进程，仍不伪造 |
