# Acceptance Samples

| AS-id | 对应 | 输入 | 预期 | verify |
|-------|------|------|------|--------|
| AS-H1 | REQ-H1 | 本 change 契约含 T01 三块 | implement-trace PASS | `verify.py implement-trace --change implementation-handoff-actions --strict` |
| AS-H2 | REQ-H2 | selftest 删改前块 | FAIL | `verify.py selftest` |
| AS-H3 | REQ-H2 | 复用无 path:line | FAIL | selftest |
| AS-H4 | REQ-H2 | 改后缺维护任务 | FAIL | selftest |

### 等价类清单

| 类 | 代表 | AS |
|----|------|-----|
| 齐备 | 三块全 | AS-H1 |
| 缺改前 | 删块 | AS-H2 |
| 缺行号 | 无 path:line | AS-H3 |
| 缺维护任务 | 无字段 | AS-H4 |

### seam × 边界类勾选

推导见 test-strategy；本表只落样本。适用：缺块/缺字段；不适用类 N/A（无运行时边界）。
