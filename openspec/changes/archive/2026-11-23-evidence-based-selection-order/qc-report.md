# QC Report: evidence-based-selection-order

**Change**: `evidence-based-selection-order`
**结论**: `pass`
**返工模式**：`—`
**attempt**: 1
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `degraded`（单 agent 串演；理由：环境缺独立编排，主会话代行）
**被审产物集**: `specs/**` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `equivalence-inventory.md` + `acceptance-attack-list.md` + `human-brief.md` + `constituent-depth.md` + `selection-matrix.md` + `architecture.md` + `test-strategy.md` + `requirement-trace.md` + `architecture-fitness.md`

> **硬隔离**：`degraded` — 本报告结论效力降级，见 limitations。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**：指令 B 落点齐；§0+selection-order+接线；未扩大 Non-Goals；commands 41/41。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass |
| Definition of Done | pass（含运行时副本条） |
| R↔V 覆盖 | pass |
| 规约无路径/代码片段 | pass |
| 双向样本 G/B | pass |
| 边界类 R↔E | pass |
| 可证伪证据 | pass（selftest） |
| 人读摘要 | pass |
| 构成深度 | pass（整表 N/A） |
| 业务落地 | pass |
| 选型顺序 selection-order | advisory — 记录 PASS |
| 术语入表 | advisory — 三术语已入 |
| 样本密度 | advisory — 可接受 |
| 对抗分级质量 | advisory — 可接受 |
| 人读文笔 | advisory — 可接受 |

## 语义对抗

### 1. 一致性
- advisory 与 fatal 是否混淆？→ VM/AGENTS 均标 advisory；双入口 fatal。

### 2. 完整性
- 是否漏「不新开选型文档」？→ Non-Goals + R5/AC4。

### 3. 可检验性
- 「改变哪个选择」机判？→ 子串「改变」；完整性归语义审查。

## 对抗 → AS

| ATK | AS |
|-----|----|
| ATK-1 | ESO-R5 |
| ATK-3 | AS-EXT-B |
| ATK-4 | AS-LOCAL-B |

## limitations

- 形状核 ≠ 选型质量语义；isolation=degraded。

## Routing

- 下一阶段 Phase 3 → Phase 4；无回流。
