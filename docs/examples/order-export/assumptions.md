# Assumptions: order-export

**Change**: `order-export`（样例）
**Owner**: engineering-backend-architect（样例）

> 状态域：open | validated | invalidated | expired  
> 与 `clarify.md` §4 对齐；本文件为独立台账副本便于审查。

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 常用筛选组合在只读副本上有覆盖索引，100k 扫描可在 30s 内流式写出 | DBA 索引清单（样例） | 达不到 30s 成功标准；需改选型 B 或加预聚合表 | `EXPLAIN` + `scripts/examples/order-export-bench.sh` 对 100k 夹具 | backend | open | 2026-12-15 |
| A2 | 单租户同时进行的导出自发需求 ≤5 | 运营访谈（样例） | 信号量过紧误伤业务或过松打满连接池 | 观测 `export_inflight` 一周；调参依据进 ADR 附录 | backend | open | 2026-12-01 |
| A3 | 手机号与收货地址为唯一必须按 PII 门控的导出列 | 合规字段清单（样例） | 漏控造成越权 PII；过控导致运营无法完成对账 | 安全评审对表 + 单测 REQ-PII | security | validated | 2026-11-22 |
| A4 | Excel/Sheets 打开 CSV 时可能执行以 `=`/`+`/`-`/`@` 开头的公式 | 历史安全事故单（样例） | 公式注入在打开文件时触发 | 负样本 T-INJECT-01；人工抽检导出文件 | backend | validated | 2026-11-22 |
| A5 | 只读副本延迟相对主库 ≤2s，导出允许该新鲜度 | SRE SLO 草案（样例） | 运营看到「列表有、导出无」的短暂不一致投诉 | 监控 replica lag；超 2s 告警并在错误文案提示「数据可能延迟」 | sre | open | 2026-12-15 |
