# Proposal: evidence-based-selection-order-redo

**Change**: `evidence-based-selection-order-redo`
**范围权威**: 用户 2026-11-23 Change B return（G3 drift / 证据 FAIL / L-B-* 未入索引）
**前置**: `evidence-based-selection-order` 能力本体已落地（模板/校验器/接线保留）

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | B 归档 evidence FAIL=1 与台账 G3 pass 矛盾；L-B-EV 被误作遗留 |
| 交付 | 先写 evidence 再冻 G3/G4；workpad PASS；INDEX/progress 登记 L-B-*；形状对齐模板 |
| 不做 | 不重做 selection-order 能力本体；不就地改原 B 归档；不改 `.opencode/skills/**` |
| 人读 brief | `human-brief.md` |

### 1.0 源材料条目清单

- `R1`：归档 evidence/verify-all.txt 为 FAIL=1（G3 drift）却台账写 pass/verified=true
- `R2`：「归档前 PASS=38」无落盘证据；先冻 G3 后写 evidence（顺序错误）
- `R3`：L-B-EV 被登记为「已知遗留」而非门禁不成立 / redo
- `R4`：INDEX 无 L-B-* 区块；同步记录表无 B 行；progress 未列 L-B-*
- `R5`：proposal/tasks/QC/review 形状不合模板；workpad 戳与 revision 声明不一致

### 1.1 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|--------|------|------|-----------|
| R1 | 证据 FAIL vs 台账 pass | 本次纳入 | 本 change workpad+evidence |
| R2 | 冻结顺序 | 本次纳入 | 先写 evidence 再写 baseline-hash |
| R3 | L-B-EV 定性 | 本次纳入 | INDEX 已知遗留 + redo 交付 |
| R4 | 索引登记 | 本次纳入 | INDEX + progress |
| R5 | 形状+环境戳 | 本次纳入 | proposal/tasks/qc/review/workpad |

> 原理上限登记：
> 1. **输入不可枚举**（触发条件 = 散文无编号）— 本轮已编号 R1–R5。
> 2. **源材料自身不完整**（触发条件 = return 未覆盖的旁路）— 完备上限 = 用户阻断清单。

## 1. Problem Statement

Change B 选型能力本体成立，但归档台账与证据互相矛盾，且把 G3 drift 伪造成遗留风险；按仓规 G3 及下游门禁作废，不得判 G5 pass。

## 2. Proposed Solution

新开收口 change：真实环境戳（对齐规则集 revision）；采证后冻结 baseline-hash；补齐产物形状；INDEX/progress 登记原 B 遗留；原 B 归档只读。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| 就地改 B 归档正文 | 快 | 少文件 | 违反只读 | 低 | 否决：归档只读 | 规则层另开例外 change |
| 最小扩展：redo change | 指令 | 可审计 | 多一份归档 | 高 | 采纳 | — |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 无运行时；规则集台账/索引 |
| 上游 / 下游 | progress/INDEX 对齐 |
| 数据 / 契约 | 不改 selection-order 语义 |
| 运维 / 部署 | 无 |
| 风险 | isolation=degraded 仍披露 |

## 5. Source Items

见 §1.0。

## 6. Explicit Non-Goals

- 不重做 `selection-order` 能力本体与模板 §0
- 不改 `.opencode/skills/**`
- 不就地改写原 B 归档正文
- 不启动 Change C/E

## 7. 需求对抗清单

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 能否改归档？ | 正文只读；只开 redo |
| 2 | 边界 | 是否重做校验器？ | Non-Goals：不重做 |
| 3 | 验收可测 | 如何证明哈希链？ | workpad PASS + 证据 FAIL=0 |
