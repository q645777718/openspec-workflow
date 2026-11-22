# Capability: codegraph-architect-impact

## Purpose

在 OpenSpec 专家配对流水线中，为架构触及与架构体检加深提供可复跑的结构影响面证据义务，并以钉死版本的 CodeGraph 工具链契约保证迁移可复述。不引入第二套图谱产品，不新造 fatal 门禁，不把图谱当作台账状态源。

## Requirements

### R1 决策语义（规则文档）

系统 SHALL 在规则文档中定义：谁在何时必须产出结构影响面证据（architect；三触发）；证据形态为可复跑命令加输出；不可用分级出口；G2 对证据节为 advisory。MUST NOT 把图谱定为状态源。

### R2 执行步骤（执行文档）

系统 SHALL 在执行文档 Phase 1 与架构体检独立流程中规定：触发判定 → ensure/status → explore → 写入 design 证据节；并写明索引 init 全量一次、日常增量 sync、禁止将全量 index 作为 Phase 1 默认步骤。

### R3 产物形状（模板）

系统 SHALL 在设计说明模板与提案模板中提供结构影响面证据节（或明确引用），字段足以支撑 advisory 核对。规约集 MUST NOT 因本 capability 而允许文件路径或代码片段进入 specs。

### R4 专家边界

系统 SHALL 在架构师专家职责边界中要求：命中强制触发时完成结构影响面评估；仍禁止写实现与在 specs 落路径。

### R5 技能挂载与计数

系统 SHALL 提供本仓自建薄技能，指导 agent 在结构问题上优先使用 CodeGraph CLI/MCP；配置清单的 design 与 independent 技能列表 MUST 引用该技能；技能计数口径 MUST 与技能库目录一致并更新允许清单。

### R6 迁移契约

系统 SHALL 提供钉死 semver 的 pin 记录、ensure/bootstrap 脚本（含 `--check`）、以及项目级 MCP 配置模板；文档 MUST 说明 openspec-init/新项目默认接线与目标仓 init。MUST NOT 以本机全局安装为唯一故事，MUST NOT vendor 引擎源码。

### R7 机制术语

系统 SHALL 在流水线词汇表中维护「结构影响面证据」「CodeGraph 迁移契约」「CodeGraph 索引同步」条目且含反例清单；领域模板仅保留摘要指针。

### R8 G2 advisory 核对

系统 SHALL 在 Phase 2 检查项中要求：架构触及 change 的 design 含结构影响面证据节，或合法 N/A / blocked / 降级声明；该核对分级为 advisory（必须记录，不单独据此判 G2 不通过）。

### R9 书面场景

系统 SHALL 提供至少两份书面场景，覆盖：命中强制触发并产出证据、以及 N/A 或不可用出口（blocked/降级/拒装风险）各至少一例。

### R10 规则变更副本同步

本 capability 的 Definition of Done MUST 含：运行时副本已同步，且其派生标记的 revision 已更新（未获用户授权时按降级条件处理并显式声明遗留风险）。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| CG-R1-1 | 规则文档含三触发/证据/出口/advisory | 静态检索规则文档 | 命中三触发、证据可复跑、分级出口、G2 advisory、非状态源 | G2 | fatal |
| CG-R2-1 | 执行文档含 Phase1 与体检步骤及增量纪律 | 静态检索执行文档 | 命中触发→explore→证据节；命中增量 sync；命中禁默认全量 index | G2 | fatal |
| CG-R3-1 | 设计/提案模板含证据节 | 静态检索模板 | design 模板含结构影响面证据节字段；proposal 有引用句 | G2 | fatal |
| CG-R4-1 | 架构师边界含强制评估 | 静态检索专家定义集 | 命中强制结构影响面评估且禁 specs 路径 | G2 | fatal |
| CG-R5-1 | 薄技能存在且 config 引用；计数一致 | 技能目录 + 配置清单 + 允许清单 | 技能目录存在；design 与 independent 均引用；计数口径与 invariants 一致 | G2/G3 | fatal |
| CG-R6-1 | pin + ensure --check + mcp 模板 | 命令/静态 | pin 有 semver；ensure --check PASS；mcp 模板含钉死版本与 serve mcp | G3 | fatal |
| CG-R7-1 | 词汇表三术语+反例 | 静态检索词汇表 | 三术语均存在且含 Avoid | G2 | fatal |
| CG-R8-1 | Phase2 检查项含 advisory 证据核对 | 静态检索执行文档 Phase2 | 命中 advisory 与证据节/N/A/blocked | G2 | fatal |
| CG-R9-1 | 书面场景 ≥2 | 静态检索场景文档 | ≥2 且覆盖强制证据与出口/N/A | G2/G3 | fatal |
| CG-R10-1 | DoD 含副本同步条 | 静态检索本规约 DoD | 命中运行时副本已同步且 revision 已更新 | G2 | fatal |
| CG-R6-2 | W0 工具链可跑 | 命令+输出 | ensure --check；init/status 或等价；explore 有输出入 evidence | G3 | fatal |

## Definition of Done

- [ ] R1–R10 对应权威源已写入且可机械核对
- [ ] W0：ensure --check + 索引可用 + explore 证据入台账/evidence
- [ ] **运行时副本已同步，且其派生标记的 revision 已更新**（未授权时按降级条件处理并显式声明）
- [ ] 双向样本覆盖本 capability 新增验证项
- [ ] 可证伪：至少对 CG-R3-1 或 CG-R6-1 完成种红→红→回滚，证据为命令加输出
- [ ] 本 change 全部 fatal 验证项通过；CG-R8-1 advisory 已记录结论
- [ ] 范围未超出 proposal Non-Goals

## Test Strategy

### 双向样本（good / bad）

| ID | 必过 G | 必失败 B |
|----|--------|----------|
| G-CG-R1-1 / B-CG-R1-1 | 规则文档含齐全决策句 | 删除三触发或非状态源句 |
| G-CG-R2-1 / B-CG-R2-1 | 执行文档含步骤与增量纪律 | 删除禁默认全量 index |
| G-CG-R3-1 / B-CG-R3-1 | 模板含证据节 | 删除证据节标题 |
| G-CG-R4-1 / B-CG-R4-1 | 架构师边界含强制评估 | 删除强制句 |
| G-CG-R5-1 / B-CG-R5-1 | 技能+config+计数一致 | 计数与目录不一致 |
| G-CG-R6-1 / B-CG-R6-1 | ensure --check PASS | 破坏 pin 或脚本 → FAIL |
| G-CG-R7-1 / B-CG-R7-1 | 三术语+Avoid | 删其一 |
| G-CG-R8-1 / B-CG-R8-1 | Phase2 含 advisory 句 | 删除核对句 |
| G-CG-R9-1 / B-CG-R9-1 | ≥2 场景 | 场景不足 |
| G-CG-R10-1 / B-CG-R10-1 | DoD 含副本条 | 删除 DoD 条 |
| G-CG-R6-2 / B-CG-R6-2 | W0 证据齐全 | 无 explore 输出 |

### 既有验证项缺口登记

- 既有门禁/交付链验证项不追溯。触发条件 = 其下次被修改。
- 「证据节存在」的 fatal 机判：显式 V1 Non-Goal；触发条件 = 对抗 #3 复评或用户另开 change。
