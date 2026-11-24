# 100k 基准结果（参考实现）

**命令**: `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/acceptance-gap-closure/evidence/perf/order-export-100k.json`
**结果**: PASS（P95 = 0.208598s ≤ 30s）

| 指标 | 值 |
|------|----|
| rows | 100000 |
| samples | 20 |
| CSV bytes | 5377941 |
| min | 0.188159s |
| P50 | 0.195704s |
| P95 | 0.208598s |
| max | 0.209417s |
| python | 3.14.0 |
| platform | macOS-26.5.1-arm64-arm-64bit-Mach-O |
| machine | arm64 |
| cpu_count | 18 |

**范围声明**: examples/order_export 参考实现（内存）；不代表服务端/BFF P95。OpenAPI/BFF/副本/断连不在本基准范围；见 `claims-ledger.md`。
**红样本**: `python3 scripts/order-export-bench.py --samples 3 --max-p95 0.000001`（默认 `--out ""`，不写绿证据）→ FAIL（`evidence/perf/red.txt`）。
