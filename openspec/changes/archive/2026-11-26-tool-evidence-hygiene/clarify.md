# Clarify: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**Owner**: `product-manager`
**状态**: `dor-ready`

> Phase 0 澄清工作纸。先定需求画像与 REQ 条目，再按适用性深挖覆盖网格；假设与决策账本须可追溯到回答与来源。

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | integration |
| 风险等级 | low |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 边界与失败处理, 术语与一致性, 完成信号, 占位符/模糊表述, 集成与外部依赖 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 纯规则文档，无用户界面；领域与数据模型: 无持久化模型 |
| 本轮问题预算 | 6 |
| 停止条件 | 关键决策均有结论或假设，且验收信号可由仓库脚本复跑核对时停止 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 在本流水线中工作的 Agent，在已用只读工具得到结论、或准备跑仓库脚本时 | 用户 |
| 成功标准（可度量） | core 规则包含三处权威锚点且 `rules_pack.py verify` PASS；运行时派生 `revision` 与规则集复算值一致 | 用户 |
| 非目标 | 不 hook Cursor Shell 进程、不修 `failed to spawn: Aborted` 根因、不新增假机械门禁 | 用户 |
| 硬约束 | 权威三落点各写各的，不互相复制决策与操作；不新增 gate-id | 假设 |

## 0″. 意图理解卡（Intent Preflight · 轻量变更的最小记录）

> 目的：进入方案与实现前，把「用户真正要的业务结果」和「会影响正确性的未知」结构化。
>
> **来源纪律**：`来源/状态` ∈ {用户确认, 仓库事实, Agent 推断, 假设, 未知}。
> **状态映射**：已确认 = 用户确认 / 仓库事实 / validated / answered；已接受 = 接受推荐；待确认 = 假设 / open；阻断 = blocked；不适用 = N/A（须理由）。
> **Agent 推断不得写成用户确认**：推断必须附验证方式，或转成 `A-id` 假设 / `Q-id` 未决问题。
> **深度自适应**：本 change 声明 `light`，每行填内容或写「无（已核对：<证据>）」；不强制填满 §2′ / §3 的全部深挖。

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 让 Agent 在已有只读证据后不再为「溯源确认」开多余 Shell，并在 Shell 启动失败时空等或连环重试前止损 | 用户确认 | `clarify.md §1′ REQ-1` |
| 用户 / 角色 | 使用本流水线的 Agent 与人类 reviewer | 用户确认 | `proposal.md Why` |
| 核心流程与范围 | 准备开 Shell / 跑约定脚本 → 过取证卫生自检 → 按需使用只读工具或一次短重试 → 继续决策 | 仓库事实 | `WORKFLOW.md`「工具取证卫生」 |
| 明确约束 | 不新增 gate-id；不改变现有 fatal/advisory 分级与被审产物集；不削弱 Pass-state 命令+输出义务 | 用户确认 | `AGENTS.md`「工具取证卫生（硬约束）」 |
| 非目标（不擅自扩展） | 不 hook Cursor Shell 进程；不修复 `failed to spawn: Aborted` 根因；不写入目标仓 user rule | 用户确认 | `proposal.md Out of Scope` |
| 已确认事实 | 仓库已有 `AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md` 三落点与 `openspec/ext/rule-packs.json` core 锚点 | 仓库事实 | `git diff -- AGENTS.md WORKFLOW.md docs/glossary.md openspec/ext/rule-packs.json` |
| Agent 推断（待验证） | 规则注入对 Agent 行为有约束力，但无法拦截 IDE 自身的 Shell 进程 | Agent 推断 | 验证方式：`python3 scripts/rules_pack.py verify` 可核对锚点存在；进程级拦截无证据 ⇒ 已登记为非目标 |
| 待确认假设 | A1：core 规则包每阶段注入足以让 Agent 读到本约束 | 假设 | `assumptions.md A1` |
| 未决决策 | 无（已核对：open-questions.md 无 open 项） | N/A | `open-questions.md` |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 接口/数据/安全/权限/性能/并发/故障恢复均为否；仅改规则文档与 rule-packs 配置 | 仓库事实 | `risk-profile.md §2` |
| 验收条件 | core 含三锚点且 `rules_pack.py verify` PASS；运行时副本 `revision` 与复算值一致 | 仓库事实 | `scripts/rules_pack.py verify`；`scripts/verify.py revision` |
| 测试维度 | normal, exception, boundary, extreme；distributed N/A: 无并发/分布式运行时 | 仓库事实 | `test-strategy.md §1` |
| 风险档位与证据 | light（纯规则文档，无对外接口/数据/权限变更） | risk-profile | `risk-profile.md §3` |

**提问记录（只列会改变结果的）**

| Q-id | 问题（一次一个） | 会改变什么（business / architecture / risk / acceptance） | 不同答案的后果 | 状态 |
|------|------------------|-----------------------------------------------------------|----------------|------|
| Q1 | 取证卫生写成决策+操作两落点，还是并入既有证据形态节？ | acceptance | 分写：权威清晰、可独立链接；并入：规则重复且难引用 | 已答（分写） |
| Q2 | 是否新增 gate-id 机械拦截多余 Shell？ | risk / acceptance | 新增：无法可靠观测工具调用，易造假门禁；不新增：靠规则注入 | 已答（不新增） |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 流水线中的 Agent（主 Agent 与 subagent） |
| 任务/旅程 | 开 Shell 或跑约定脚本前的取证自检 |
| 数据与实体 | 无持久化实体；规则锚点与派生副本标记 |
| 接口/集成 | `rules_pack.py` 解析锚点；`flow_gate` 每阶段注入 core 包 |
| 质量属性 | 规则可检索、可复跑核对、无假门禁 |
| 约束 | 不新增 gate-id、不改分级；副本同步为派生方向 |
| 未知 | 无（已核对：risk-profile 逐信号为否或已登记） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-1 | 规则集必须含「工具取证卫生」决策、操作与术语三落点，并由 core 规则包每阶段注入 | 用户 | P0 | `python3 scripts/rules_pack.py verify` PASS 且三锚点可解析 | verified |

## 2. 覆盖网格

> 状态 ∈ {Clear, Partial, Missing}。适用性 ∈ {必答, 条件, N/A}；N/A 必须在证据/处置给理由。

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 三落点是否覆盖够用即停/溯源按需/非 Shell 优先/Aborted 规避 | 必答 | Clear | `AGENTS.md` 决策节 + `WORKFLOW.md` 操作节 + `docs/glossary.md` 术语 |
| 2 | 领域与数据模型 | 是否引入新实体或持久化 | N/A | Clear | N/A: 无持久化模型，仅规则文档 |
| 3 | 交互与 UX 流程 | 是否改变用户交互 | N/A | Clear | N/A: 无用户界面 |
| 4 | 非功能质量属性 | 规则包体量与 token 预算是否可控 | 条件 | Clear | `python3 scripts/rules_pack.py measure` 记录各包 reduction_pct |
| 5 | 集成与外部依赖 | core 包是否含新锚点并能被 `flow_gate` 注入 | 条件 | Clear | `openspec/ext/rule-packs.json` core `anchors` + `rules_pack.py verify` |
| 6 | 边界与失败处理 | Aborted 时是否禁止空等/连环重试并给替代路径 | 必答 | Clear | `WORKFLOW.md` 第 4 条「Aborted 规避」 |
| 7 | 约束与权衡 | 是否新增 gate-id 或改动分级 | 必答 | Clear | `AGENTS.md` 明写不新增 gate-id、不改分级 |
| 8 | 术语与一致性 | 机制术语是否入词汇表且单一权威 | 条件 | Clear | `docs/glossary.md`「工具取证卫生」条目含 `_Avoid_` |
| 9 | 完成信号 | 何谓完成、由何核对 | 必答 | Clear | `rules_pack.py verify` + `verify.py revision/copies/pinned-skills` |
| 10 | 占位符/模糊表述 | 是否残留「待补/TODO」 | 必答 | Clear | 三落点已落盘，无占位词 |

## 2′. 歧义扫描

> N/A: 未知度 low 且风险 low；纯规则文档无需求歧义，唯一 P0 REQ 的可判定例子见 §2″。

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-1 | 开 Shell 前先过取证卫生自检 | WHEN 已用只读工具得到结论 THEN 不得再为溯源开 `ls` / `git remote`；WHEN Shell 报 Aborted THEN 至多短重试一次后换只读路径 | 无 | AS-TEH-1 |

## 3. 问题卡

无待澄清问题（理由：需求来自用户明确痛点，约束与非目标已由 proposal 固化）。

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | core 规则包每阶段注入足以让 Agent 读到本约束 | `openspec/ext/rule-packs.json` core 锚点 | 规则存在但运行时不生效 | `python3 scripts/rules_pack.py verify` | engineering-technical-writer | validated | 2026-11-26 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 是否新增 gate-id 拦截多余 Shell | 不新增；复用规则注入与 advisory 记录 | 用户明确 | spec / design | decided |
| D2 | 权威落点如何切分 | 决策入 `AGENTS.md`，操作入 `WORKFLOW.md`，术语入 `docs/glossary.md` | 用户明确 | spec / design / contract | decided |
| D3 | 运行时如何生效 | 经 core 规则包注入，并同步派生 SKILL 副本 | 用户明确 | contract / ops | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 指标 | 计数 | 清单（可写「无」） |
|------|------|-------------------|
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |
