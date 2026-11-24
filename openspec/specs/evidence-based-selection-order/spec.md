---
capability: evidence-based-selection-order
change: evidence-based-selection-order
status: synced
---

# 规约：evidence-based-selection-order（证据型选型顺序）

> 本规约只描述规则与行为，不出现文件路径与代码片段。术语见词汇表。

## Purpose

让 Phase 1 选型默认本地优先：先判定沿用现状与最小扩展是否满足硬约束，仅在有缺口时外查，且每项外查必须回答改变哪个选择；不新开第二套选型文档，不替代架构决策记录。

## Requirements

### R1 四步闸存在

选型矩阵必须含选型顺序四步闸，且①②③④四行齐全、每行退出条件非空。非技术选型可整节声明不适用并附理由，但理由中仍须含沿用现状判定一句话。

### R2 本地基线候选

非不适用时，候选集合必须包含沿用现状或最小扩展之一（禁止仅列外部中间件）。

### R3 外查纪律

第三步若未触发须写理由；若触发外查，证据中必须含「改变」以表明改变哪个选择。

### R4 Spike 与 Kill

当最小实验结论标明假设未验证时，淘汰条件清单必须非空。

### R5 校验器与接线

必须存在专用校验器子命令（advisory，严格模式升为失败），并同时出现在执行文档命令表与 Phase 2 检查项；规则文档登记为 advisory 类；词汇表收录选型顺序、本地优先、外查触发。

### R6 既有选型核增强

既有选型校验在非不适用时，候选同样须含沿用或最小扩展。

## Acceptance Criteria

- **AC1**：本变更选型矩阵用四步闸记录「先查本地再决定是否外查」。
- **AC2**：好样本通过；删四步闸 / 外查无「改变」/ 候选全外部 在严格模式失败。
- **AC3**：子命令∈命令表且 Phase 2 检查项可检索；advisory 清单含本项。
- **AC4**：未引入第二套选型文档体系；未改上游技能库正文。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| ESO-R1-1 | 四步闸齐备 | 解析核对 | §0 四行且退出条件非空或合法 N/A | Phase 2 / Phase 3 | advisory |
| ESO-R2-1 | 本地基线候选 | 解析核对 | 候选含沿用或最小扩展 | Phase 2 / Phase 3 | advisory |
| ESO-R3-1 | 外查改变纪律 | 解析核对 | 未触发有理由；触发含改变 | Phase 2 / Phase 3 | advisory |
| ESO-R4-1 | 未验证⇔Kill | 解析核对 | Spike 未验证时 Kill 非空 | Phase 2 / Phase 3 | advisory |
| ESO-R5-1 | 子命令双入口 | 集合/检索 | ∈命令表且 Phase 2 可检索 | Phase 2 | fatal |
| ESO-R6-1 | 既有选型核 | 解析核对 | 纯外部候选 ⇒ selection 失败 | Phase 2 / Phase 3 | fatal |

## Definition of Done

- [x] 模板 §0 与 design 证据列已写入
- [x] selection-order 子命令已实现并接进命令表与 Phase 2 检查项
- [x] AGENTS advisory 增列；词汇表三术语
- [x] selftest 三坏样本抓住
- [x] 本 change selection-matrix 用 §0；selection-order 绿；commands 41/41
- [x] 未引入第二套选型文档
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**（未授权时按规则层降级为 advisory：显式死文档声明并入遗留风险，不得静默跳过）

## Test Strategy

### 双向样本

- `G-ESO-R1-1`：§0 四行齐 ⇒ 通过
- `B-ESO-R1-1`：删 §0 ⇒ 不通过
- `G-ESO-R3-1`：③ 未触发: 理由 ⇒ 通过
- `B-ESO-R3-1`：③ 外查链接无「改变」⇒ 不通过
- `G-ESO-R2-1`：候选含最小扩展 ⇒ 通过
- `B-ESO-R2-1` / `B-ESO-R6-1`：候选全外部中间件 ⇒ selection 不通过

### 既有验证项缺口登记

（无既有项被修改而不给样本；本 change 新增项均成对。既有 selection 加权核未改语义主干，仅增本地基线条并配 B 样本。）
