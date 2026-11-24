# Archive Report — order-export-dogfood

**归档时间**: 2026-11-24T08:41+0800（初次归档 01:00；收口重冻 08:41）
**结论**: archived

## 交付摘要

- Change E：把 `docs/examples/order-export` 升级为真实 change，交付可运行参考实现 + 测试 + 变异 + 四判据 + 全流程证据。
- 参考实现：`examples/order_export/order_export.py`（筛选/租户隔离、固定列、BOM/公式转义、PII 权限、容量/超时、状态版本单调、审计、并发信号量）。
- 测试：19 个 unittest；定向变异（去掉版本守卫）只让 `T-STALE` 变红。
- 四判据在 E 上实际运行：`ambiguity-scan` / `selection-order` / `fault-derivation` / `implement-trace` 全 PASS。
- 第三批校准：`evidence/blind-test.md` 记录盲测（漏问 1：状态乱序；加戏 0），沉淀触发信号/反例/验证方式。
- 文档同步：README 最近变更 + 四子命令；样例 test-strategy §4′/§4″、coverage 改 passing、README 指向 E。

## 门禁与证据

| 门禁 | 结论 | baseline-hash | 说明 |
|------|------|---------------|------|
| G2 | pass（attempt 3） | `5350a1c35aab` | QC attempt 2 在最终内容后；R1/R3/R8 与计数已修 |
| G3 | pass（attempt 6） | `4f2b6913e92e` | 收口时活动态重跑，证据含 G4/G5 共 5 行 |
| G4 | pass（attempt 4） | `715ee51e06e2` | 收口时重冻；独立审查 attempt 1/2 return，attempt 3 因通道失败降级并披露 |

- `evidence/verify-all.txt`：**PASS=39 FAIL=0 SKIP=0**（含 COMMAND 行）；workpad 核到 **5 行门禁**（G0/G2/G3/G4/G5）且 PASS——收口时在活动态重跑，闭合此前「证据只核 3 行」的冻结顺序缺口。
- `evidence/test-results.md`：19 个测试全 pass。
- `evidence/mutation/mutation-out.txt`：指定用例变红。
- `evidence/gates/*.txt`：四判据实际输出。

## 遗留风险（非阻断，已记录）

| ID | 问题类别 | 落点 | 触发条件 |
|----|----------|------|----------|
| L-E-ISO | 最终 Review isolation=degraded | `review-report.md` | 有独立编排时可重跑第三轴；禁止就地改归档 |
| L-E-COV | coverage 未单列 T-ENC-03/400 审计行 | `coverage-matrix.md` | 下次改测试矩阵时 |
| L-E-VM | `OE-R8-1` 通过判据未写「成功/拒绝均写审计」 | `specs/order-export/spec.md` | 下次改 R8 验证项时 |
| L-E-R6 | `OE-R6-1` 混装超时与状态单调 | 同上 | 下次拆分验证项时 |
| L-E-PROP | proposal 源材料小节名为 5/5.1，非模板 1.0/1.1 | `proposal.md` | 下一轮统一 proposal 模板命名时；scope 闭包 PASS |

## 归档动作

- `.openspec.yaml` status → `archived`。
- change 目录移动到 `openspec/changes/archive/2026-11-24-order-export-dogfood/`。
- 归档目录只读；后续修订须新 change 承接。
