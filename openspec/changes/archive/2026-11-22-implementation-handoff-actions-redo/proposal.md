# Proposal: implementation-handoff-actions-redo

**Change**: `implementation-handoff-actions-redo`
**范围权威**: 用户 2026-11-22 Change D return 五条阻断
**前置**: `implementation-handoff-actions` 能力本体已落地（模板/校验器/接线保留）

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | D 归档台账/证据链断裂 + 嵌套污染；能力本体可保留 |
| 交付 | 真实环境戳 workpad；G0–G5 哈希=复算；全绿证据；形状补齐；progress 对齐 |
| 不做 | 不重做三块模板/`implement-trace`/selftest 本体；不改 `.opencode/skills/**` |
| 人读 brief | `human-brief.md` |

### 1.0 源材料条目清单

- `R1`：规范证据 verify-all 为 FAIL（workpad drift）却台账写 pass
- `R2`：同一门禁多套哈希（workpad/证据/嵌套/progress）
- `R3`：归档嵌套同名目录混合污染（A sync-fix 内容）
- `R4`：规范 workpad 环境戳为 fixture:local@local
- `R5`：proposal/tasks/QC/review/archive-report 形状与 sha12 错误

### 1.1 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|--------|------|------|-----------|
| R1 | 证据 FAIL vs 台账 pass | 本次纳入 | 本 change workpad+evidence |
| R2 | 多套哈希 | 本次纳入 | 冻结采证后写哈希 |
| R3 | 嵌套污染 | 本次纳入 | 已迁 `_quarantine-2026-11-22-d-nested-pollution`（授权清理） |
| R4 | 环境戳 | 本次纳入 | workpad 首行 `Mac:/Users/amireux/Documents/project/openspec-workflow@8642540a9a43` |
| R5 | 形状+sha12 | 本次纳入 | proposal/tasks/qc/review/archive-report |

> 原理上限登记：
> 1. **输入不可枚举**（触发条件 = 散文无编号）— 本轮已编号 R1–R5。
> 2. **源材料自身不完整**（触发条件 = return 未覆盖的旁路）— 完备上限 = 用户五条阻断。

## 1. Problem Statement

Change D 能力本体（三块模板、`implement-trace`、selftest、40/40）成立，但归档台账与证据互相矛盾，且归档内嵌套混合目录；不得判 G5 pass。

## 2. Proposed Solution

新开收口 change：真实环境戳 + 采证后冻结 baseline-hash；补齐产物形状；对齐 progress；原 D 归档只读（仅授权迁出嵌套污染）；登记原归档遗留。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| 就地改 D 归档正文 | 快 | 少文件 | 违反只读 | 低 | 否决：归档只读 | 规则层另开例外 change |
| 最小扩展：redo change | 指令 | 可审计 | 多一份归档 | 高 | 采纳 | — |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 无运行时；规则集台账/索引 |
| 上游 / 下游 | progress/INDEX 对齐 |
| 数据 / 契约 | 不改 implement-trace 语义 |
| 运维 / 部署 | 无 |
| 风险 | 形状核≠真实仍属 advisory |

## 5. Source Items

见 §1.0。

## 6. Explicit Non-Goals

- 不重做 `implement-trace` 能力本体与模板三块
- 不改 `.opencode/skills/**`
- 不就地改写原 D 归档正文（嵌套污染除外，已授权迁出）
- 不启动 B/C/E

## 7. 需求对抗清单

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 能否改归档？ | 只迁污染；正文只读 |
| 2 | 边界 | 是否重做校验器？ | Non-Goals：不重做 |
| 3 | 验收可测 | 如何证明哈希链？ | workpad PASS + 证据 FAIL=0 |
