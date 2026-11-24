# Coverage Matrix: order-export-dogfood

**Change**: `order-export-dogfood`
**Owner**: testing-integration
**落点提示**: G3 证据副本见 `evidence/coverage-matrix.md`。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-FILTER | EQ-FILTER | 负：跨租户/错状态 0 行 | T-FILTER-01 | L1 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k filter` → 2 tests OK | passing |
| REQ-FILTER | EQ-FILTER | 正：空 status 导出该租户全量 | T-FILTER-02 | L1 | `... -k empty_status` → OK | passing |
| REQ-FIELD | EQ-FIELD | 负：未知列 400 | T-FIELD-01 | L1 | `... -k unknown_field` → OK（400） | passing |
| REQ-ENCODE | EQ-ENC | 正：UTF-8 BOM + 固定列 | T-ENC-01 | L1 | `... -k csv_bom` → OK | passing |
| REQ-ENCODE | EQ-ENC | 负：`=SUM` 前缀转义 | T-ENC-02 | L1 | `... -k formula` → OK（`'=`） | passing |
| REQ-PII | EQ-PII | 负：无 PII 权限 403 | T-PII-01 | L1 | `... -k pii` → OK（403） | passing |
| REQ-PII | EQ-PII | 正：有权限含明文 | T-PII-02 | L1 | `... -k pii` → OK | passing |
| REQ-CAP | EQ-CAP | 负：100001 行 413 | T-CAP-01 | L1 | `... -k row_cap` → OK（413） | passing |
| REQ-CAP | EQ-CAP | 正：恰好 100000 行 | T-CAP-02 | L1 | `... -k capacity_boundary` → OK | passing |
| REQ-FAIL | EQ-FAIL | 负：超 deadline 408 | T-FAIL-01 | L1 | `... -k deadline` → OK（408） | passing |
| REQ-CONC | EQ-CONC | 负：第 6 路拒绝 | T-CONC-01 | L1 | `... -k semaphore` → OK | passing |
| REQ-AUDIT | EQ-AUDIT | 负：审计无 PII 正文 | T-AUDIT-01 | L1 | `... -k audit` → OK | passing |
| REQ-AUDIT | EQ-AUDIT | 正：审计字段齐 | T-AUDIT-02 | L1 | `... -k audit` → OK | passing |
| REQ-AUDIT | EQ-AUDIT | 正：成功导出写审计 | T-AUDIT-03 | L1 | `... -k export_writes_success_audit` → OK | passing |
| REQ-AUDIT | EQ-AUDIT | 负：拒绝导出写 aborted 审计 | T-AUDIT-04 | L1 | `... -k export_writes_rejection_audit` → OK | passing |
