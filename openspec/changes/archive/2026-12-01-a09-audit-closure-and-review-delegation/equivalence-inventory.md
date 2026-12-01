# Equivalence Inventory: a09-audit-closure-and-review-delegation

| 行 ID | 维度 | 等价分区 | 期望 | 覆盖 |
|-------|------|----------|------|------|
| INV-1 | store | signed/unsigned | signed verify true | A09-1 |
| INV-2 | challenge | match/mismatch/missing | only match pass | A09-2 |
| INV-3 | archive | match/drift/missing | match PASS | A09-3 |
| INV-4 | review mode | fresh/delegated/degraded | delegated needs decision | A09-4 |
| INV-5 | overlay | match/drift/missing（旧归档产物 vs G3/G5 基准） | match=G3/G5 基准一致 PASS；drift/missing=FAIL | A09-5 |

## 活库勾选

| 探针 ID | 处置 |
|---------|------|
| P-1 | A09-1 |
| P-5 | A09-5（overlay 对账探针） |
