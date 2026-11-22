---
capability: tdd-loop-readability
change: tdd-readability-hardening
status: synced
---

# 规约：tdd-loop-readability（TDD 循环可读性）

> 本规约只描述规则与行为，不出现文件路径与代码片段。术语见词汇表。

## Purpose

在不改写上游测试驱动技能正文的前提下，恢复每实现切片的 Refactor 义务，并以台账收口行与校验器形状核作为 Phase 3 出口的 fatal 条件；构造与测试夹具膨胀以 advisory 提示。

## Requirements

### R1 规则层显式覆盖上游「循环内不做 Refactor」

规则文档与执行文档**必须**声明：本流水线 Phase 3 的测试驱动循环为 Red→Green→**Refactor**；并**显式点名**覆盖上游测试驱动技能中「Refactoring is not part of the loop」类表述。上游技能库正文**必须**保持字节不变（由技能基线核对）。

### R2 Refactor 收口行形状

每个已完成的实现 ticket，台账**必须**在固定节「Refactor 收口」中有对应数据行，取值仅为：

- `done` 且附**非空最短自述**；或  
- `N/A` 且附**非空理由**。

禁止空自述的 `done`。缺行或不合规 ⇒ 不得判 Phase 3 出口通过。

### R3 校验器子命令与双入口

**必须**存在专门校验器子命令（名称在设计说明钉死为资产角色「收口行核对」）判定 R2 形状，并核对 companion 技能存在性与规则层覆盖句可检索性。该子命令**必须**同时出现在：① 执行文档命令表；② Phase 3 出口检查项。

### R4 本仓 companion 技能

**必须**存在本仓自建 companion 技能，内容至少含：RGR 三步重申、构造注入软预算、测试 Factory/Builder/Object Mother 正反例、与深模块设计技能的查阅挂钩。该技能**不得**加入固定斜杠 pinned 清单。Phase 3 实现开场**必须**加载它；阶段进入协议对存在性做核对。

### R5 构造与夹具 soft 预算（advisory）

当生产侧构造参数个数 ≥ 8，或测试 arrange 对同一领域对象出现 ≥ 3 次裸构造时，执行者**应当**在台账进度或 Confusions 记一条 advisory 记录。本条**不得**单独作为 Phase 3 出口 fatal。

## Acceptance Criteria

- **AC1**：规则层可检索到 RGR 覆盖声明与对上游 no-refactor 句的显式点名；技能基线显示上游测试驱动技能未改。
- **AC2**：已完成实现票均有合规收口行；校验器对缺行/空自述样本 FAIL。
- **AC3**：收口行核对子命令 ∈ 命令表且 ∈ Phase 3 检查项。
- **AC4**：companion 技能存在且未入 pinned；开场必载纪律已写进执行文档。
- **AC5**：R5 在 companion/执行文档中可检索，且分级为 advisory。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| TLR-R1-1 | 规则层覆盖句与上游技能未改 | 检索 + 技能基线 | 覆盖句命中 ≥1；上游测试驱动技能相对基线无改动 | Phase 2 / Phase 3 | fatal |
| TLR-R2-1 | 收口行形状 | 解析核对（脚本） | 每个已完成实现票有 `done(自述)` 或 `N/A(理由)`；禁止空自述 | Phase 3 | fatal |
| TLR-R3-1 | 子命令双入口 | 集合/检索 | 子命令∈命令表且 Phase 3 检查项可检索到该名 | Phase 2 / Phase 3 | fatal |
| TLR-R4-1 | companion 存在且非 pinned | 存在性 + pinned 清单差集 | companion 存在；pinned 清单不含它 | Phase 2 / Phase 3 | fatal |
| TLR-R5-1 | soft 预算为 advisory | 文档核对 | 可检索软预算且标明 advisory / 不挡 G3 | Phase 2 | advisory |

## Definition of Done

- [x] 规则层 RGR 覆盖与 Phase 3 规程已写入
- [x] companion 技能已创建且非 pinned
- [x] 收口行核对子命令已实现并接进命令表与 Phase 3 检查项
- [x] 技能口径已更新为 33=24+5+4
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**
- [x] `verify.py refactor-log` 与 `skill-count` 对好样本 PASS、种红 FAIL

## Test Strategy

### 双向样本（good / bad）

- **`G-TLR-R1-1`**：规则层含覆盖句且上游测试驱动技能未改 ⇒ 通过。
- **`B-TLR-R1-1`**：删去覆盖句（保留其余）⇒ 不通过。
- **`G-TLR-R2-1`**：已完成票均有 `done(合并重复辅助函数)` 类自述 ⇒ 通过。
- **`B-TLR-R2-1`**：收口行写 `done` 无自述，或缺行 ⇒ 不通过。
- **`G-TLR-R3-1`**：命令表与 Phase 3 检查项均含收口行核对子命令名 ⇒ 通过。
- **`B-TLR-R3-1`**：从命令表或 Phase 3 检查项删去该名 ⇒ 不通过。
- **`G-TLR-R4-1`**：companion 存在且不在 pinned 清单 ⇒ 通过。
- **`B-TLR-R4-1`**：删除 companion 目录，或把它写入 pinned ⇒ 不通过（本 change 对「写入 pinned」以清单检索判定）。
- **`G-TLR-R5-1`**：文档含 ≥8 / ≥3 软预算且标 advisory ⇒ 通过。
- **`B-TLR-R5-1`**：把软预算写成 G3 fatal ⇒ advisory 核对记 fail（不升格挡本 capability 其他 fatal 时由质检记录）。

### 既有缺口登记

- 本 capability 新增验证项均已成对样本。  
- 跨 capability 未改行不追溯。触发条件 = 其下次被修改。

### 边界类覆盖

本 capability 作用于流水线规程，不适用目标系统边界类枚举；边界类差集声明为 **N/A（规程类 change）**，理由 = 无目标运行时输入域。

### 可证伪证据

见 `evidence/falsifiability-refactor-log.md`（种红：空 done / 缺 companion）。
