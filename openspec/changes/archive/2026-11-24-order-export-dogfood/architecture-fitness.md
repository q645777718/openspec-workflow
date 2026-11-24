# architecture-fitness · order-export-dogfood

## 1. 架构约束

| ID | 约束 | 说明 | 可执行核对命令 | 频率 |
|----|------|------|----------------|------|
| AC1 | 仅标准库 | 不引入第三方运行依赖 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests` | 每次 G2/G3 |
| AC2 | 固定列 schema | 未知列 400 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k unknown_field` | 每次 G3 |

## 2. QAS fitness

| QAS | 可执行 fitness | 通过断言 | 证据指针 |
|-----|----------------|----------|----------|
| QAS-PII | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k pii` | 403 + 有权限明文 | evidence/test-results.md |
| QAS-CAP | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k row_cap` | 413 | evidence/test-results.md |
| QAS-TIME | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k deadline` | 408 | evidence/test-results.md |
| QAS-STALE | `python3 scripts/dogfood-order-export-mutation.py` | 指定用例变红 | evidence/mutation/mutation-out.txt |

## 3. Seam 影响面

| Seam | 是否触发 | 命令 | 输出摘要 | N/A 理由 |
|------|----------|------|----------|----------|
| S-1 | N/A | — | — | 理由：单模块纯函数，无跨 seam/跨进程/新基础设施 |

## 4. ADR 一致性

| 引用 ADR | 可解析 | Consequences | Revisit Triggers | 备注 |
|----------|--------|--------------|------------------|------|
| N/A | N/A | — | — | 理由：ADR-0001 在 change 目录，不进 docs/adr；本 change 无难回退全局决策 |
