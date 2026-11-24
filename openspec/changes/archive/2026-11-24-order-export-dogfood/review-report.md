# Review Report: order-export-dogfood

**Change**: `order-export-dogfood`
**结论**: `pass`
**返工模式**: `—`
**attempt**: 3
**审查者角色**: `engineering-code-reviewer`（只审不修）
**isolation**: `degraded`（独立编排在 attempt 3 连续流式/网络失败；本轮由主 Agent 按同一清单做最终回归复核，结论效力降级并披露）
**被审产物集**: 实现（`examples/order_export/**`、`scripts/dogfood-order-export-mutation.py`）+ 文档同步（`README.md`、`docs/examples/order-export/**`）+ 规约（`specs/order-export/spec.md`）+ 契约/设计/证据

## 结论

本结论**只对该覆盖范围成立**；**不得**把 `pass` 表述为「代码没问题」。

最终回归：19 个 unittest 全绿；定向变异只让 `test_stale_status_does_not_overwrite_new` 变红；`all --change order-export-dogfood` = PASS=39 FAIL=0；`selftest` exit 0；四判据在 E 上实际 PASS。

## Standards 轴

| ID | 发现 | 处置 |
|----|------|------|
| S1 | 仅标准库（`hashlib`/`threading`/`time`），无第三方依赖 | accept |
| S2 | 模块函数单一职责：筛选/投影/编码/容量/审计分离 | accept |
| S3 | 命名与错误码（400/403/408/413）清晰、可测试 | accept |
| S4 | 测试 19 例覆盖 R1–R8，含正反边界 | accept |

### 本轴未覆盖

- 正确性缺陷的独立判定 → 已知空白（规约集登记）
- 安全专项/渗透测试 → 不由本轴替代
- 性能退化判定 → 性能基准支援角色只出证据，不评判

## Spec 轴

| ID | 发现 | 处置 |
|----|------|------|
| P1 | R1–R8 与 VM 8 行一一对应，R↔V 闭合 | accept |
| P2 | 双向样本 8 组 G/B 成对；边界类 10 类 7 适用 + 3 N/A 有理由 | accept |
| P3 | R1 认证边界显式列为参考实现范围外，场景与测试同义 | accept |
| P4 | R3 `+ - @` 与 R8 成功/403/400 审计均有测试 | accept |
| P5 | 无 scope creep：未接真实 DB/HTTP/UI/Excel/定时/跨租户 | accept |

### 本轴未覆盖

- 架构债热点扫描 → 架构体检（独立流程）
- 正确性缺陷 → 已知空白

## Architecture & Risk 轴

| ID | 发现 | 处置 |
|----|------|------|
| A1 | `TenantSemaphore` 已加锁，避免并发计数竞态 | accept |
| A2 | deadline 每 1000 行中途检查，避免只在末尾超时 | accept |
| A3 | 审计成功/拒绝均写；拒绝写 `aborted:<reason>`，不含 PII 正文 | accept |
| A4 | PII 口径：默认列集 200 无 PII；显式请求 PII 列 403 | accept |
| A5 | 公式注入四前缀（`= + - @`）统一转义 | accept |

### 本轴未覆盖

- 安全漏洞专项测试/渗透 → 不替代
- 性能退化判定 → 无归属角色（基准师只出证据）
- 正确性缺陷 → 已知空白
- isolation=degraded：本轴结论为最终回归复核，非独立第三轴

## 意见表态汇总

全部意见已表态（accept）。前两轮 Blocking 均已关闭：

| 轮次 | 阻断 | 关闭证据 |
|------|------|----------|
| attempt 1 | §4′ N/A 短路、Phase 2 缺接线、契约/台账/链接/DoD、R1/R3/R8 覆盖 | 代码、WORKFLOW、19 测试、QC attempt 2 |
| attempt 2 | 契约 15 计数、台账时序、test-results 时间 | 契约 19、台账每门禁最新行、test-results 00:12 |
| attempt 3 | —（无剩余阻断） | PASS=39；selftest exit 0 |

## limitations

- `isolation=degraded`：最终回归由主 Agent 执行；独立审查在 attempt 3 因流式/网络失败未完成。
- 本结论覆盖不到：真实 DB/HTTP/UI/Excel/定时/跨租户（均为 Non-Goals）。
- 未解决的未知：生产环境性能与鉴权边界不在参考实现范围。

## 复核记录

- 上轮（attempt 2）：return-to-phase-3 —— 契约两处 15、台账时间早于裁决、test-results 时间不实。
- 本轮：契约改为 19；台账每门禁仅保留最新行且时间晚于 QC/证据；test-results 改为 00:12；19 测试、变异、四判据、`all` 全绿。
