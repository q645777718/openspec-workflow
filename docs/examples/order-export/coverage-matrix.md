# Coverage Matrix: order-export

**Change**: `order-export`（样例，已由 Change E 升级为可运行）
**Owner**: testing-integration
**证据**：真实执行见 `openspec/changes/archive/2026-11-24-order-export-dogfood/evidence/test-results.md`；本文件不再使用 planned 占位。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-FILTER | 同租户同状态 | 负：跨租户/错状态 0 行 | T-FILTER-01 | L1 | Change E：`python3 -m unittest ... -k filter` → OK | passing |
| REQ-FIELD | 固定列 | 负：未知列 400 | T-FIELD-01 | L1 | Change E：`... -k unknown_field` → 400 | passing |
| REQ-ENCODE | BOM + 公式转义 | 负：`=SUM` 前缀转义 | T-ENC-01/T-ENC-02 | L1 | Change E：`... -k csv_bom` / `-k formula` → OK | passing |
| REQ-PII | 有/无 PII 权限 | 负：无权限 403 | T-PII-01/T-PII-02 | L1 | Change E：`... -k pii` → OK | passing |
| REQ-CAP | 100000 / 100001 | 负：超限 413 | T-CAP-01/T-CAP-02 | L1 | Change E：`... -k row_cap` / `-k capacity_boundary` → OK | passing |
| REQ-FAIL | deadline | 负：超时 408 | T-FAIL-01 | L1 | Change E：`... -k deadline` → OK | passing |
| REQ-CONC | 5 路 / 第 6 路 | 负：第 6 路拒绝 | T-CONC-01 | L1 | Change E：`... -k semaphore` → OK | passing |
| REQ-AUDIT | 审计字段 | 负：无 PII 正文 | T-AUDIT-01/T-AUDIT-02 | L1 | Change E：`... -k audit` → OK | passing |
