---
capability: implementation-handoff-actions
change: implementation-handoff-actions
status: spec'd
---

# 规约：implementation-handoff-actions（实现交接三动作）

> 本规约只描述规则与行为，不出现文件路径与代码片段。术语见词汇表。

## Purpose

让实现票在编码前/中/后留下可机判的交接形状：读哪些路径、如何证明进入真实调用、如何验可读；不改写上游实现技能正文。

## Requirements

### R1 实现票三块必填

每张实现票必须包含「改前读路径」「改中走真实入口」「改后验可用验可读」三块且非空。不适用票（骨架/闭环/测试一体化/联调/发布）除外。文档类变更可整表声明不适用并附理由。

### R2 改前形状

改前块必须含结构问答命令或合法不适用声明；复用必须含源码定位（路径与行号）或合法不适用声明。

### R3 改中形状

改中块必须含失败用例的红证据指针，并同时记录正常与失败各一次的结果指针。

### R4 改后形状

改后块必须记录相对预计影响面的漏掉与新增（可显式写无），以及独立评审者可执行的可读性维护任务。

### R5 校验器与接线

必须存在专用校验器子命令（advisory，严格模式升为失败），并同时出现在执行文档命令表与 Phase 3 出口检查项；规则文档登记为 advisory 类；词汇表收录三术语。

### R6 禁止改上游实现技能

上游实现技能正文必须保持字节不变。

## Acceptance Criteria

- **AC1**：模板与本变更契约实现票含三块。
- **AC2**：好样本通过；删改前块 / 复用无行号 / 缺维护任务 在严格模式失败。
- **AC3**：子命令∈命令表且 Phase 3 检查项可检索；advisory 清单含本项。
- **AC4**：上游实现技能相对基线无改动。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| IHA-R1-1 | 三块存在 | 解析核对 | 实现票三块非空或整表不适用 | Phase 3 | advisory |
| IHA-R2-1 | 改前 codegraph/行号 | 解析核对 | 含结构问答或 N/A；复用含行号或 N/A | Phase 3 | advisory |
| IHA-R3-1 | 改中红+正常/失败 | 解析核对 | 含红且同时正常与失败 | Phase 3 | advisory |
| IHA-R4-1 | 改后漏掉/新增+维护任务 | 解析核对 | 两行齐全且含维护任务 | Phase 3 | advisory |
| IHA-R5-1 | 子命令双入口 | 集合/检索 | ∈命令表且 Phase 3 可检索 | Phase 2 / Phase 3 | fatal |
| IHA-R6-1 | 上游技能未改 | 技能基线 | 无 diff | Phase 2 / Phase 3 | fatal |

## Definition of Done

- [x] 模板三块与 Seams 下游列已写入
- [x] implement-trace 子命令已实现并接进命令表与 Phase 3 检查项
- [x] AGENTS advisory 增列；词汇表三术语
- [x] selftest 三坏样本抓住
- [x] 本 change 契约票带三块；implement-trace 绿；commands 40/40
- [x] 上游 implement 技能未改
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**

## Test Strategy

### 双向样本

- `G-IHA-R1-1`：契约含三块 ⇒ 通过
- `B-IHA-R1-1`：删改前块 ⇒ 不通过
- `G-IHA-R2-1`：复用含 path:line ⇒ 通过
- `B-IHA-R2-1`：复用无 path:line ⇒ 不通过
- `G-IHA-R4-1`：含维护任务 ⇒ 通过
- `B-IHA-R4-1`：缺维护任务 ⇒ 不通过

### 既有验证项缺口登记

（无既有项被修改而不给样本；本 change 新增项均成对。）
