# Clarify: architecture-fitness-gates

**Change**: `architecture-fitness-gates`
**Owner**: `product-manager`
**状态**: `dor-ready`

> Phase 0 澄清工作纸。用户指示「后面的按推荐进行」⇒ 下列决策均为**用户接受推荐**（退出前须总确认）。

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | API,integration |
| 风险等级 | medium |
| 未知度 | low |
| 必答维度 | 功能范围与行为,集成与外部依赖,边界与失败处理,约束与权衡,完成信号,占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 无 UI；领域与数据模型: 无新持久化实体；非功能质量属性: 量具自证由 selftest/命令承担，不另立运行时 QAS；术语与一致性: 沿用既有机制术语 |
| 本轮问题预算 | 4 |
| 停止条件 | `四决策关闭且拆解/跨能力表成文；或 escalate 规则冲突` |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 架构师/质检/审查员在 Phase 1–4 需要可复跑的架构适应度证据，而非散文断言 | 用户（brief） |
| 成功标准（可度量） | Seam 无证据 ⇒ strict FAIL；仅「人工检查」的高优 QAS ⇒ strict FAIL；CodeGraph 不可用但兜底有输出 ⇒ 可通过；`architecture-fitness` 进 ALL_CHECKS | 用户（brief） |
| 非目标 | 不升 fatal gate-id；不做 Change C；不硬编码具体语言栈；未授权不改运行时副本 | 用户 |
| 硬约束 | Python stdlib；新语义先 advisory + `--strict`；WIP=1 | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 软件架构师、方案质检、代码审查员、主 Agent |
| 任务/旅程 | 设计时声明 fitness/Seam/ADR → 机械核对 → 审查引用证据 |
| 数据与实体 | architecture-fitness 四节表；ADR 链接；evidence/architecture/** |
| 接口/集成 | `verify.py architecture-fitness`；可选 CodeGraph CLI/MCP；通用兜底命令 |
| 质量属性 | 可复跑、缺证据可检出、不可用时有降级路径 |
| 约束 | stdlib；advisory 默认；不伪造 CodeGraph 输出 |
| 未知 | （无阻断未知；推荐项已覆盖） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-FIT | 高优先级 QAS 的 fitness 必须是可执行命令 + 阈值/断言 + 结果证据；禁止「人工对照」 | 用户 | P0 | strict 下「人工检查」FAIL；正样本 PASS | open |
| REQ-SEAM | 命中 Seam/公共接口/跨进程时必须有 CodeGraph 命令+摘要，或兜底工具命令+实际输出 | 用户 | P0 | 无证据 strict FAIL；仅兜底有输出 PASS | open |
| REQ-ADR | 被引用 ADR 可解析，且含 Consequences / Revisit Triggers；难回退决策缺 ADR ⇒ advisory/strict | 用户 | P0 | 缺节 strict FAIL；有节 PASS | open |
| REQ-WIRE | `architecture-fitness` 接入命令表、AGENTS advisory、config G2/G3 paths、selftest 正负样本 | 用户 | P0 | commands 含子命令；selftest 绿 | open |
| REQ-TPL | 模板 architecture-fitness + design §2/§4 + review Architecture & Risk 引用纪律 | 用户 | P0 | 模板存在；审查轴要求可核对 | open |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | fitness 四节 + 校验器行为边界 | 必答 | Clear | REQ-FIT/SEAM/ADR/TPL |
| 2 | 领域与数据模型 | 无新持久化 | N/A | Clear | N/A: 量具扩展，无领域表 |
| 3 | 交互与 UX 流程 | 无 UI | N/A | Clear | N/A: 无前端 |
| 4 | 非功能质量属性 | 运行时 QAS 非本 change 交付 | N/A | Clear | N/A: fitness 检查命令本身即度量 |
| 5 | 集成与外部依赖 | CodeGraph 与兜底命令契约 | 必答 | Clear | D1；REQ-SEAM |
| 6 | 边界与失败处理 | 缺文件/缺命令/双无/整表 N/A 规则 | 必答 | Clear | D1–D3 |
| 7 | 约束与权衡 | stdlib、advisory、未授权副本 | 必答 | Clear | 方向锚 |
| 8 | 术语与一致性 | 沿用机制术语 | N/A | Clear | N/A: 不新增词汇表机制词 |
| 9 | 完成信号 | selftest + all/strict + 接线 | 必答 | Clear | REQ-WIRE |
| 10 | 占位符/模糊表述 | 禁止人工对照冒充 fitness | 必答 | Clear | design §2 纪律 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | CodeGraph 不可用时 Seam 如何合格？ | 兜底策略 | design/fitness/verify | 5 | 1 | 5 | 兜底+输出；双无 ADVISORY/strict FAIL | blocked 等人装 | **A** | 用户接受推荐 | A | P0 |
| Q2 | 新检查默认分级？ | gate 分级 | AGENTS/verify | 5 | 1 | 5 | advisory + `--strict` | 直接 fatal gate-id | **A** | 用户接受推荐 | A | P0 |
| Q3 | ADR 核对范围？ | ADR 检查面 | fitness §4 | 4 | 1 | 4 | 被引用 ADR 必须可解析+Consequences/Revisit | 仅新 ADR 文件名存在 | **A** | 用户接受推荐 | A | P0 |
| Q4 | 难回退决策缺 ADR？ | architecture 增强 | check_architecture | 4 | 1 | 4 | advisory；strict FAIL | 忽略 | **A** | 用户接受推荐 | A | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 可用反引号命令或已声明工具名表达 fitness/兜底，无需第三方库解析 | 既有 verify.py | 无法机械核命令 | selftest 正负样本 | engineering-software-architect | open | 2026-12-15 |
| A2 | 「高优先级 QAS」可从 design 表列或显式标记解析 | design 模板 | 漏检/误检 | selftest 夹具 | engineering-software-architect | open | 2026-12-15 |
| A3 | 未授权不同步运行时副本不影响本 change 规则层验收（advisory 死文档声明） | A 的先例 + 用户硬约束 | 运行时不生效 | revision 检查 + 台账声明 | 主 Agent | open | 2026-12-15 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | CodeGraph 不可用 | 兜底命令+实际输出；双无 ⇒ ADVISORY / strict FAIL | 用户接受推荐 | design / AS / ops | decided |
| D2 | 门禁分级 | `architecture-fitness` 先 advisory；不新增 fatal gate-id | 用户接受推荐 | spec / design / ops | decided |
| D3 | ADR 范围 | 被引用 ADR 可解析 + Consequences + Revisit Triggers | 用户接受推荐 | design / adr | decided |
| D4 | 难回退无 ADR | advisory；`--strict` FAIL | 用户接受推荐 | design / adr / AS | decided |
| D5 | 整表 N/A | 仅无触发项时允许；有触发则逐行 N/A 须理由 | 用户接受推荐（brief） | design / AS / ops | decided |
| D6 | 运行时副本 | 未授权不改（归档验收若需 revision PASS 则一次性同步派生标记） | 用户接受推荐 | spec / ops | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号
