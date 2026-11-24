# 归档勘误：2026-11-24-order-export-dogfood

**性质**：勘误（erratum）。**归档原文不改**（历史证据不可变）；本文件逐条声明归档中失实或未执行的测试声明，并给出纠正落点。
**纠正落点**：`docs/examples/order-export/test-strategy.md`、`docs/examples/order-export/coverage-matrix.md`、`docs/examples/order-export/claims-ledger.md`。
**日期**：2026-11-24

| # | 归档原文（文件:行） | 原文声明 | 实际证据 | 纠正 |
|---|---------------------|----------|----------|------|
| 1 | `test-strategy.md:37` | 性能「100k 夹具 P95≤30s；命令见 coverage REQ-CAP」 | 原 19 个测试无任何计时断言；`coverage REQ-CAP` 只有 `-k row_cap` / `-k capacity_boundary`；`scripts/examples/order-export-bench.sh` 不存在 | 已补 `T-PERF-01` 与 20 样本基准；**只代表参考实现**，服务端 P95 标 planned（CL-14） |
| 2 | `test-strategy.md:40` | 契约「OpenAPI：POST /api/orders/export 状态码与 Content-Type；schema 头 X-Export-Schema」 | 无 OpenAPI 文件、无 HTTP 层；`constituent-depth.md` 自述「未接 HTTP」 | 改为「契约（模块级）已执行」+「契约（HTTP/OpenAPI）planned」（CL-08/CL-09） |
| 3 | `test-strategy.md:24` | 「L3 经 BFF 真实下载抽检」 | 15 行 coverage 全为 L1；无 BFF 代码 | 改为 L3 planned（CL-10） |
| 4 | `test-strategy.md:41` | 故障注入「副本超时、客户端断开、信号量打满」均适用 | §4′ S6 自述「未触发: 无外部依赖」；`standards/java.md` 引用的 `T-FAIL-02` 不存在 | 信号量=已执行；副本超时=N/A；断连=planned（CL-11/CL-12） |
| 5 | `test-strategy.md:82` | 403/413/429/200+csv 契约测试「必须绿」 | 429 无测试；403/413 是进程内 `ExportError.code`，非 HTTP 响应 | 标 planned（CL-09） |
| 6 | `architecture.md:101` / `selection-matrix.md:72` | `real 0m18.4s` 性能记录 | 原文自标「样例记录（模拟）」 | 以实测 20 样本 P95=0.187231s 取代（CL-02） |
| 7 | `evidence/verify-all.txt` | `test-evidence: PASS` | 只证明 15 个 passing TID 有匹配 pass 明细，**不**证明性能/契约/BFF 已验证 | 本 change 扩展 `test-evidence`：声明「是」但无证据/写 planned 判矛盾 |
| 8 | `specs/order-export/spec.md` AC1 | 19 个 unittest 全绿 | 现为 20 个（新增 100k 基准用例） | Phase 5 同步时更新为 20（见本 change delta spec R9） |

## 不改变的边界

- 归档目录中的文件、门禁基准哈希、审查报告均未修改；本勘误不重算归档门禁。
- 归档中**仍然成立**的声明（19 个 unittest 的范围、定向变异、租户/PII/容量/审计）保持有效；`CL-01` 已用 20 个测试复核。
