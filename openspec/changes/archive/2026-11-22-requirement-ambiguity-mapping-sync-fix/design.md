# Design: requirement-ambiguity-mapping-sync-fix

**Change**: `requirement-ambiguity-mapping-sync-fix`

## 0. 分步（S1–S5）

S1 五条收口；S2 共享规约+INDEX；S3 selftest；S4 QC/证据；S5 verify 归档。

## 1. Architecture Overview

文档/量具收口；无新运行时服务。

## 2. 质量属性 / QAS

| ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|----|------|------|------|------|---------------|
| QAS-1 | INDEX 无 #19 | 人工/文档核对失败 | 有行 | INDEX | `rg -n "requirement-ambiguity-mapping" openspec/specs/INDEX.md` |
| QAS-2 | status≠synced | 核对失败 | synced | 共享 spec | `rg -n "^status:" openspec/specs/requirement-ambiguity-mapping/spec.md` |
| QAS-3 | 缺三坏样本 | selftest 漏检 | 抓住 | verify.py | `python3 scripts/verify.py selftest` |
| QAS-4 | QC 缺机械表 | QC 不成立 | 节存在 | qc-report | `rg -n "Mechanical checks" openspec/changes/requirement-ambiguity-mapping-sync-fix/qc-report.md` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A 新收口 change | 归档只读 | 合规 | 多一份产物 | 高 | 采纳 | — |
| B 改归档 | 快 | 违纪律 | 不可逆污染 | 低 | 否决 | — |

## 3′. 机制如何支撑

INDEX/status/VM/DoD/selftest/QC 分别支撑 BL1–BL3。

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据（→ architecture-fitness） | 下游实现票 |
|------|------|----------------|----------|--------------------------------------|------------|
| S-Index | 共享索引 | 登记行 | 删行则 F1 失败 | N/A: 文档索引 | T01 |
| S-Selftest | 校验器 | 三坏样本 | 删变异则漏检 | N/A: 量具 | T02 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 | advisory vs fatal | advisory | 与 AGENTS | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| INDEX 漏登 | 忘记补行 | 下游找不到 capability | rg 无命中 | T01 AC |

## 7. API / Contract Changes

> N/A: 无跨端契约。

## 8. Data Model / DDL

> N/A: 无持久化。

## 9. Security / Privacy

> N/A: 无 PII。

## 10. Walking Skeleton

W0 N/A — 文档/量具收口。

## 11. Observability

> N/A: 无运行时指标。

## 12. Rollout

文档落盘即生效。

## 13. Open Questions

无。

## 14. References

用户收口指令；归档 A。
