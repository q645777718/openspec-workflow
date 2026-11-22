# Delta: human-readable-layer（新 capability）

## ADDED Requirements

### R1 人读摘要必产与形状

新 change 进入设计说明同轮时，**必须**产出人读摘要，且同时满足：

1. 含固定五节：一句话问题、关键决策、不做、验收一句话、任务依赖概览；
2. 各节为非空实质内容（不得仅留模板占位）；
3. **不得**引入规约集未声明的新行为；与规约冲突时以规约集为准；
4. **不得**含实现文件路径或代码片段（与规约纪律一致）。

仅规则生效后的新 change 适用；历史归档不追溯。

### R2 模板扫读节

提案、设计说明、任务清单三类模板**必须**含扫读摘要节；作者填写时不得删除该节标题。

### R3 门禁分级

对人读摘要的**形状**核对为 **fatal**（由方案质检阶段执行，证据须可复跑）。  
对文笔/修辞好坏的复核至多为 **advisory**，**不得**单独据此判门禁不通过。

### R4 落地载体

人读层以模板、规则文档、执行文档与校验器承载；**不得**为此新增斜杠技能目录计入流水线技能口径。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| HB-R1-1 | 人读摘要五节非空 | 校验器 human-brief | 活动且有设计说明的 change 形状 PASS | Phase 2 | fatal |
| HB-R1-2 | 缺摘要或空占位 | 校验器 human-brief | FAIL | Phase 2 | fatal |
| HB-R2-1 | 三类模板含扫读摘要 | 校验器 human-brief | 模板核对 PASS | Phase 2 | fatal |
| HB-R3-1 | 文笔非 fatal | 规则文档声明 + QC 记录 | 文笔仅 advisory | Phase 2 | advisory |
| HB-R4-1 | 无新增斜杠技能 | 技能计数允许清单 + pinned | 口径 33/4；pinned 不含非斜杠 companion `tdd-readability` | Phase 2 | fatal |

## Definition of Done

- [x] 人读摘要模板与三类扫读节已落地
- [x] 校验器 human-brief 子命令与命令表接线
- [x] 规则文档 Phase 2 清单含人读形状 fatal 与文笔 advisory
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**

## Test Strategy

### 双向样本

| ID | G | B |
|----|---|---|
| G-HB-R1-1 / B-HB-R1-1 | 五节非空 → PASS | 缺文件或空节 → FAIL |
| G-HB-R2-1 / B-HB-R2-1 | 模板含扫读摘要 → PASS | 删扫读摘要标题 → FAIL |

### 既有缺口登记

- 无（新 capability）。触发条件 = 本 capability 下次被修改时复核样本。

### 边界类

N/A + 理由：本 capability 为规则集文档形状，不适用运行时边界类十条。

### 可证伪证据

见 `evidence/falsifiability-human-brief.md`（种红缺节 FAIL → 恢复 PASS）。
