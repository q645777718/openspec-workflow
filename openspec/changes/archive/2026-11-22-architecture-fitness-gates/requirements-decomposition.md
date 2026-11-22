# 需求拆解文档: architecture-fitness-gates

**需求源模式**: B（会话归档：`prd-input.md`）+ A（仓库：`AGENTS.md` 结构影响面段 / `WORKFLOW.md` Phase 1 ①′）  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/adr/` + Change A 归档产物

> Phase 0 出口强制产物。缺本文件不得进入 Phase 1。  
> 决策口径：用户「后面的按推荐进行」⇒ 推荐项均标**用户接受推荐**。

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 可执行架构适应度表 | 四节模板：约束 / QAS fitness / Seam 影响面 / ADR 一致性 | P0 |
| BP2 | 机械核对 architecture-fitness | 缺文件、缺命令/阈值、Seam 无证据、ADR 缺节、非法整表 N/A | P0 |
| BP3 | 设计与审查接线 | design §2/§4 纪律；Phase 4 Architecture & Risk 必须引用证据或 N/A+理由 | P0 |
| BP4 | 规则/配置/selftest 接线 | 命令表、AGENTS advisory、config G2/G3 paths、正负样本 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注（含 REQ ID） |
|----|---------------------|------------------|--------|----------|----------|--------------------------|
| IX1 | design 声明高优先级 QAS | architecture-fitness 必须有对应 QAS fitness 行（命令+阈值+证据） | 设计规约 | 架构适应度核对 | 缺行/人工对照 ⇒ ADVISORY；strict FAIL | REQ-FIT |
| IX2 | 变更命中 Seam/公共接口/跨进程 | 必须产出 CodeGraph 或兜底命令的影响面证据并写入 fitness §3 | 结构设计 | 结构影响面证据 | 双无 ⇒ ADVISORY；strict FAIL | REQ-SEAM |
| IX3 | CodeGraph 不可用 | 改走已声明兜底工具/命令并保留实际输出 | 结构影响面证据 | 通用命令兜底 | 无兜底输出 ⇒ 同 IX2 失败策略 | REQ-SEAM；D1 |
| IX4 | Phase 4 Architecture & Risk 轴开审 | 报告必须引用 architecture-fitness 证据，或写 N/A+理由 | 代码审查 | 架构适应度产物 | 无引用且无 N/A ⇒ 报告形状/复审不成立 | REQ-TPL |
| IX5 | 设计含难回退决策 | 必须有可解析 ADR（含 Consequences / Revisit Triggers） | 设计规约 | ADR 治理 | 缺 ADR ⇒ ADVISORY；strict FAIL | REQ-ADR；D4 |

- [ ] 无跨能力联动 —— （不适用：多能力有触发关系，已用 IX1–IX5 成文）

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| `verify.py architecture-fitness` | 校验器 | 主 Agent / CI / Phase 2–3 | 新子命令 |
| CodeGraph CLI/MCP | 外部工具 | Phase 1 架构师 | 可不可用；不可用走兜底 |
| 通用兜底命令（依赖分析/契约测试等） | 项目声明 | fitness §3 | 必须有实际输出 |
| `templates/architecture-fitness.md` | 规则集 | Phase 1 填写 | G2 被审产物 |
| `evidence/architecture/**` | Phase 3 | G3 / 审查 | G3 paths |

## 4. 业务约束

- 仅 Python 标准库
- 新语义门禁先 advisory；`--strict` 升 FAIL；不新增 fatal gate-id
- 未授权不修改用户作用域运行时副本
- 禁止伪造 CodeGraph/兜底输出；禁止用「人工对照」充当 fitness
- 整表 N/A 仅当无触发项；有触发则逐行 N/A 必须给理由

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| CodeGraph 环境缺失被静默跳过 | 假绿 | D1：双无 ADVISORY/strict FAIL |
| 「高优先级」解析歧义 | 漏检 | selftest 夹具钉死解析约定 |
| 运行时副本未同步 | 规则层绿、运行时死文档 | DoD 条 + 台账显式声明（未授权） |
| 与既有 check_architecture 重叠混淆 | 双重要求不清 | 保留候选方案检查；ADR 义务单独 advisory/strict |

## 6. Non-Goals

- 不实现 Change C（test-evidence / quality-metrics）
- 不把 architecture-fitness 升为独立 fatal gate-id
- 不 vendor CodeGraph 引擎源码；不以全局安装为唯一故事
- 不硬编码某一语言的 lint/构建命令作为唯一合法 fitness

## 7. 业务落地映射（强制 · 与构成深度表正交）

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A  

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|------------|
| BL1 | 高优 QAS 可机械证伪 | fitness §2 + check 命令/阈值/证据 | REQ-FIT；G-/B- 人工对照负样本 |
| BL2 | Seam 变更有影响面证据或合法降级 | fitness §3 + CodeGraph/兜底规则 | REQ-SEAM；Seam 无证据负样本 |
| BL3 | 被引用 ADR 可解析且可再访 | fitness §4 + Consequences/Revisit | REQ-ADR；缺 Revisit 负样本 |
| BL4 | 接线可发现、可复跑 | ALL_CHECKS + 命令表 + config paths + selftest | REQ-WIRE |
| BL5 | 审查轴不丢架构证据 | review-report 模板强制引用/N/A | REQ-TPL |
