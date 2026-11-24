# 声明台账（Claims Ledger）：order-export

**Change**: `order-export`（活样例）
**用途**：把「测试声明」与「实际证据」逐项对齐。状态域只有 `verified` / `N/A` / `planned`。
**纪律**：
- `verified` 必须给**可复跑命令 + 实际输出/证据文件**；
- `N/A` 必须给理由；
- `planned` 必须给 owner 与触发条件，**不得**计为已验证；
- 归档 change 的历史声明以 `openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/archive-errata/2026-11-24-order-export-dogfood.md` 为准（归档原文不改）。

| ID | 声明 | 状态 | 证据 / 理由 | Owner | 日期 |
|----|------|------|-------------|-------|------|
| CL-01 | 20 个 unittest 全绿 | verified | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -v` → `Ran 20 tests ... OK`（`evidence/dogfood/tests-out.txt`） | testing-integration | 2026-11-24 |
| CL-02 | 100k 参考实现 P95 ≤ 30s | verified | `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/perf/order-export-100k.json` → samples=20, P50=0.195704s, P95=0.208598s, max=0.209417s（`evidence/perf/order-export-100k.json`） | testing-integration | 2026-11-24 |
| CL-03 | 定向变异（去掉版本守卫）被抓 | verified | `python3 scripts/dogfood-order-export-mutation.py` → `MUTATION CAUGHT`（`evidence/dogfood/mutation-out.txt`） | testing-integration | 2026-11-24 |
| CL-04 | 租户隔离 / PII / 公式注入 | verified | `... -k pii` / `-k formula` / `-k filter` → OK（`evidence/dogfood/tests-out.txt`） | testing-integration | 2026-11-24 |
| CL-05 | 容量 100k / 100001 边界 | verified | `... -k capacity_boundary` / `-k row_cap` → OK（`evidence/dogfood/tests-out.txt`） | testing-integration | 2026-11-24 |
| CL-06 | deadline 408 与状态版本单调 | verified | `... -k deadline` / `-k stale_status` → OK（`evidence/dogfood/tests-out.txt`） | testing-integration | 2026-11-24 |
| CL-07 | 信号量第 6 路拒绝 | verified | `... -k semaphore` → OK（`evidence/dogfood/tests-out.txt`） | testing-integration | 2026-11-24 |
| CL-08 | OpenAPI `POST /api/orders/export` 契约 | planned | 样例无 HTTP 层；触发=接入 Export API 或 BFF 时补 OpenAPI 契约测试 | testing-integration | 2026-11-24 |
| CL-09 | HTTP 403/413/429/200+csv 契约全绿 | planned | 样例仅模块级 `ExportError.code`，不构成 HTTP 契约；触发同上 | testing-integration | 2026-11-24 |
| CL-10 | L3 经 BFF 真实下载抽检 | planned | 样例无 BFF；触发=接入 BFF | testing-integration | 2026-11-24 |
| CL-11 | 只读副本超时故障注入 | N/A | 样例无只读副本/远程查询 | testing-integration | 2026-11-24 |
| CL-12 | 客户端断连故障注入 | planned | 样例无 HTTP 流式响应；触发=接入流式下载 | testing-integration | 2026-11-24 |
| CL-13 | 质量度量（lint/复杂度/重复率/依赖安全） | N/A | 纯标准库参考实现，不交付生产应用（`evidence/quality-metrics.md`） | testing-integration | 2026-11-24 |
| CL-14 | 服务端/BFF P95（生产环境） | planned | 需真实部署环境与压测；当前基准只代表参考实现；触发=接入真实部署环境 | testing-lead | 2026-11-24 |

## 计数

- verified：7（CL-01..CL-07）
- N/A：2（CL-11、CL-13）
- planned：5（CL-08、CL-09、CL-10、CL-12、CL-14）
- **已执行且无证据的声明：0**
