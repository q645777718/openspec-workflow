# Coverage Matrix: order-export（活样例）

**Change**: `order-export`
**Owner**: testing-integration
**证据**：`openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/dogfood/tests-out.txt`（20 tests OK）与 `evidence/perf/order-export-100k.json`。
**纪律**：`passing` 行必须在测试结果明细中有对应 pass 行；未执行项不写 passing。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-FILTER | 同租户同状态 | 负：跨租户/错状态 0 行 | T-FILTER-01 | L1 | `... -k filter` → 2 tests OK | passing |
| REQ-FILTER | 空 status | 正：导出该租户全量 | T-FILTER-02 | L1 | `... -k empty_status` → OK | passing |
| REQ-FIELD | 固定列 | 负：未知列 400 | T-FIELD-01 | L1 | `... -k unknown_field` → OK | passing |
| REQ-ENCODE | BOM + 公式转义 | 负：`=SUM` 前缀转义 | T-ENC-01/T-ENC-02/T-ENC-03 | L1 | `... -k csv_bom` / `-k formula` → OK | passing |
| REQ-PII | 有/无 PII 权限 | 负：无权限 403 | T-PII-01/T-PII-02 | L1 | `... -k pii` → OK | passing |
| REQ-CAP | 100000 / 100001 | 负：超限 413 | T-CAP-01/T-CAP-02 | L1 | `... -k row_cap` / `-k capacity_boundary` → OK | passing |
| REQ-PERF | 100k 参考实现 | 负：P95>30s 则失败 | T-PERF-01 | L2 | `... -k perf_100k` → OK；`scripts/order-export-bench.py --samples 20 --out openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/perf/order-export-100k.json` → P95=0.208598s | passing |
| REQ-FAIL | deadline | 负：超时 408 | T-FAIL-01 | L1 | `... -k deadline` → OK | passing |
| REQ-CONC | 5 路 / 第 6 路 | 负：第 6 路拒绝 | T-CONC-01 | L1 | `... -k semaphore` → OK | passing |
| REQ-AUDIT | 审计字段 | 负：无 PII 正文 | T-AUDIT-01/T-AUDIT-02/T-AUDIT-03/T-AUDIT-04/T-AUDIT-05 | L1 | `... -k audit` → OK | passing |
| REQ-HTTP | HTTP 契约 | 负：403/413/429 的 HTTP 语义 | T-HTTP-01 | L3 | planned：无 HTTP 层；触发=接入 Export API | planned |
| REQ-BFF | BFF 下载链路 | 负：下载中断 | T-BFF-01 | L3 | planned：无 BFF；触发=接入 BFF | planned |
| REQ-REPLICA | 副本超时 | 负：语句超时 → 504/503 | T-REPLICA-01 | L3 | N/A: 样例无只读副本；owner=testing-integration；处置=接入副本时补 | gap |
