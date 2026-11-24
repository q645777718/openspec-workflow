# Test Results — order-export-dogfood

## 汇总

| 项 | 值 |
|----|-----|
| 命令 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -v` |
| 时间 | 2026-11-24T00:12+0800 |
| 通过 | 19 |
| 失败 | 0 |
| 跳过 | 0 |

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-FILTER-01 | pass | test | `-k filter` → 2 tests OK |
| T-FILTER-02 | pass | test | `-k empty_status` → OK |
| T-FIELD-01 | pass | test | `-k unknown_field` → OK（400） |
| T-FIELD-02 | pass | test | `-k invalid_number` → OK（400） |
| T-ENC-01 | pass | test | `-k csv_bom` → OK（BOM） |
| T-ENC-02 | pass | test | `-k formula` → OK（前缀转义） |
| T-ENC-03 | pass | test | `-k formula_injection_plus_minus_at` → OK |
| T-PII-01 | pass | test | `-k pii` → OK（403） |
| T-PII-02 | pass | test | `-k pii` → OK（有权限明文） |
| T-CAP-01 | pass | test | `-k row_cap` → OK（413） |
| T-CAP-02 | pass | test | `-k capacity_boundary` → OK（100000） |
| T-FAIL-01 | pass | test | `-k deadline` → OK（408） |
| T-CONC-01 | pass | test | `-k semaphore` → OK（第 6 路拒绝） |
| T-AUDIT-01 | pass | test | `-k audit` → OK（无 PII） |
| T-AUDIT-02 | pass | test | `-k audit` → OK（字段齐） |
| T-AUDIT-03 | pass | test | `-k export_writes_success_audit` → OK |
| T-AUDIT-04 | pass | test | `-k export_writes_rejection_audit` → OK |
| T-AUDIT-05 | pass | test | `-k export_writes_400_audit` → OK |
| T-STALE-01 | pass | test | `-k stale_status` → OK |
