# Design: command-style-dynamic-dispatch

**Change**: `command-style-dynamic-dispatch`  
**范围权威**: `proposal.md` + Phase 0 对齐记录 + `CONTEXT.md`  
**前置假设**: 专家清单与 Routing Rules 主责表保持现状；校验器 `scripts/verify.py` 可扩展子命令；用户稍后授权运行时副本同步（未授权则 DoD 该条降级 advisory）

> 本设计遵守 `templates/design.md`：S1→S5 渐进确认。带 `stale` 不得进 G2。

## 0. 填写顺序（AI 填 / 人工逐步确认）

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + proposal Non-Goals / 主路径 | 范围遗漏或越界 | **human-ok**（用户「继续」） |
| S2 | §4 Seams + §7 API/Contract | 边界与可测性 | **human-ok** |
| S3 | §2 QAS + §3 候选 + §5 决策/ADR | 难回退是否够硬 | **human-ok**（用户「继续」） |
| S4 | §6 失败模式 + §10 W0 + §12 落地顺序 + §14 逻辑流 | 逻辑断层与闭环 | **human-ok** |
| S5 | 转入 `acceptance-samples.md` + `execution-contract.md` + 规约 | 可测性与票粒度 | **human-ok** |

## 1. Architecture Overview

本 change 改的是 **openspec-workflow 规则集本体**（文档 + 配置 + 校验器），不是业务应用运行时。入口是主 Agent 在阶段进入 / 回流 / 支援触发点读取配置清单派发表，写出台账「下一跳 Command」，再串行派发专家清单内的 subagent。

```text
[事件/状态] → [主 Agent 匹配 dispatch_table]
                    ├─ 生效 Command（priority 最小）→ [workpad 记录] → [串行派发 expert]
                    └─ 其余命中 → [待派/并行轨道登记]
[verify dispatch] ← 形状核对（row-id ∈ 表；缺字段 FAIL）
```

**工作区现状（研究笔记）**：未提交 diff 已部分写入 AGENTS / WORKFLOW / glossary / `config.dispatch_table`，但 `verify.py` **尚无** `dispatch` 子命令（与 WORKFLOW 命令表声称不一致）。Phase 3 应以契约票**调和草稿 + 补校验器**，禁止再开第二套正文。

**主路径（V1）**：支援命中或回流事件 → 表驱动选角 → Command 入账 → 派发 → advisory 记录是否触发。

**Non-Goals**：见 `proposal.md` §6（整包）。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 可审计选角 | 出现支援或回流事件 | 主 Agent 发出含 row-id 的下一跳 Command 或显式登记未触发 | workpad 有 Command 行或「未触发」记录 | 派发表 + Command 记录 seam | 检索台账三字段；场景剧本走读 |
| QAS-2 禁表外派发 | 台账出现 `row-id` ∉ 表或缺字段 | 校验器 FAIL，不得伪称合规 | `verify dispatch` 非零退出 | S-VerifyDispatch | 好样本 PASS / 种红 FAIL（ERROR/WHY/FIX） |
| QAS-3 串行不变量 | 多行同时命中 | 仅 priority 最小一条生效；其余入待派轨道；无并行 in-progress | 生效 Command ≤1；WIP=1 | priority + 待派登记 | 场景：双命中剧本；检索待派段非空 |
| QAS-4 无第二运行时 | 规则集与派生副本 | 无 LangGraph/ACP 运行时依赖；术语 Avoid 命中 | 文档与依赖清单无运行时引入 | ADR-0005 + Non-Goals | 检索禁止引入句；副本 revision 同步（授权后） |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 规则层 Command + 声明式表 | 可审计、对齐铁律 | 与 WIP=1/单一状态兼容 | 无并行吞吐 | 高 | **采纳**（Phase 0 + ADR-0005） | 见 ADR Revisit |
| B Send 并行 fan-out | 吞吐 | 多 worker | 改串行状态机 | 低 | **否决** | 显式放宽并行的 change |
| C LLM 无表路由 | 灵活 | 实现快 | 不可复算 | 中 | **否决** | 接受放弃 fatal 形状核对 |
| D 图编排运行时 | 可视化 | 现成库 | 第二状态源 | 低 | **否决** | 允许双状态源的规则变更 |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-DispatchTable | 配置清单 `dispatch_table` ↔ 规则文档语义段 | 行字段：`id` / `event` / `expert` / `priority` / `kind` / `trigger`；`id` 全局唯一；`expert` ∈ 专家清单；`kind` ∈ {support, cross_phase_return}；priority 越小越高 | 删除表或语义段后，主 Agent 无法合法选支援/回流下一跳；形状核对无权威行集 |
| S-CommandRecord | 台账「下一跳 Command」记录 ↔ 主 Agent 派发动作 | 必填：`row-id`（∈ 表）+ `expert` + `event`；写入者仅主 Agent；每次至多一条生效（WIP=1） | 删除记录纪律后，派发不可审计；`verify dispatch` 无法对账 |
| S-VerifyDispatch | 校验器 `dispatch` 子命令 ↔ 配置清单 + 台账 | 输入：仓库根 + 活动 change 台账；输出：PASS/FAIL + ERROR/WHY/FIX；只做形状与成员资格，不做漏派语义 | 删除子命令后，WORKFLOW 命令表与可复跑证据断裂；表外派发无法机械抓取 |
| S-OrchestratorBoundary | 专家定义集（编排者）↔ 主 Agent 裁决权 | 编排者可建议下一跳，**不得**写生效 Command / 改路由；与铁律「编排者不干活 / 单一对外入口」一致 | 删除边界句后，子专家可自路由，门禁与 WIP=1 不可审计 |

**Seam 选择理由**：四个 seam 覆盖「表权威 / 记录 / 机械核对 / 人设边界」；不新增业务应用模块。理想上对外行为只测 S-VerifyDispatch + 文档一致性检索。

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 派发形态 | A/B/C/D（§3） | A | 可审计且不破坏串行/单一状态 | [ADR-0005](../../../docs/adr/0005-command-style-dispatch-not-graph-runtime.md) |
| D2 V1 作用域 | 支援+回流 vs 改主责表 | 支援+回流 | Phase 0 Q2=B | —（Phase 0 已决） |
| D3 裁决权 | 仅主 Agent vs 专家可发 | 仅主 Agent | 单一对外入口 | — |
| D4 选角依据 | 声明式表 vs 自由路由 | 声明式表，表外不得派 | 可复算 | — |
| D5 机械核对深度 | 形状 vs 漏派机判 | 仅形状 + row-id∈表 | 漏派难无歧义机读 | ADR-0005 Revisit-3 |
| D6 术语落点 | 词汇表 vs 仅 CONTEXT | 机制术语进词汇表；CONTEXT 保留领域摘要 | ADR-0004 | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 表外派发 | Command.`row-id` ∉ `dispatch_table` 或 expert ∉ 清单 | 当前派发非法；下游门禁证据不可信 | `verify dispatch` FAIL | 禁止派发；修正 row-id 或补表行后重派 |
| Command 缺字段 | 缺 `row-id` / `expert` / `event` | 台账不可对账 | 同上 | 补全后再派；报告不成立类比：不得 pass |
| 多命中静默丢弃 | 只派一条却不登记其余命中 | 支援链丢失 | 场景走读 / 人工审台账 | 规程强制待派段；QC/审查抽查 |
| 文档与校验器漂移 | WORKFLOW 声称有 `dispatch` 但实现缺失（现状） | 「可复跑」假阳性 | `verify commands` / 子命令集合差集 | W0+T 票先对齐命令表与实现 |
| 旧按需表双源 | AGENTS 残留正文 + dispatch_table | 触发判据漂移 | 检索双份正文 | 迁移票删除旧表，只留链接 |
| 副本未同步 | 规则集已改、派生副本未更新 | 运行时死文档 | `verify copies` / revision 比较 | DoD 条；未授权则 advisory + 遗留风险 |
| 误吞独立流程 | wayfinder 等写入派发表 | 路由边界破坏 | 表 kind 审计 + proposal Non-Goals | V1 禁止；改选须新 change |

## 7. API / Contract Changes

| 契约 | 变更 | 兼容性 | 验证 |
|------|------|--------|------|
| 派发表行 schema（配置清单） | 新增 `dispatch_table` 数组行约定 | 新增字段；旧 config 无表则 V1 空表 ⇒ 支援派发全 blocked 于「表外不得派」 | `verify dispatch` + 好/坏样本 |
| 台账 Command 记录形状 | 新增必填三元组字段约定 | 旧 workpad 无 Command 段时：无派发记录则不检；一旦出现 Command 行则强制形状 | 同上 |
| 校验器 CLI | 新增子命令 `dispatch` | 向后兼容（新子命令）；命令表必须同步登记（判据可达性） | `verify commands` + `dispatch` 自测 |

**跨端契约适用？** 否。N/A 理由：本 change 不跨 FE·BE，不引入 HTTP/MQ/事件对外接口；契约面仅为规则集内部配置 schema 与校验器 CLI。

## 8. Data Model Changes

**持久化适用？** 否。N/A 理由：无数据库或迁移；唯一「状态」载体仍为 Markdown 台账（workpad），本 change 只扩展其记录字段约定，不改存储引擎。

## 9. Migration Strategy

1. **调和工作区草稿**：以 Phase 0/1 决策为准审阅未提交 AGENTS/WORKFLOW/glossary/config diff；保留对齐部分，删改越界表述。  
2. **旧按需表**：确认规则文档仅保留链接/指针到 `dispatch_table`，无第二份触发正文。  
3. **校验器**：实现 `dispatch` 并登记命令表；用种红证明 FAIL。  
4. **台账模板**（可选）：增加 Command 表示例行。  
5. **回滚**：单票可 `git checkout` 单文件；不引入特性开关（规则文档无运行时开关）。  
6. **副本**：规则集冻结后同步 Cursor/ZCode；未授权则降级声明。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 配置清单可读出 `dispatch_table`；缺字段/`row-id`∉表时校验器可 FAIL；命令表含 `dispatch` |
| 最薄路径 | config 行 → `verify dispatch` 对 fixture workpad → PASS/FAIL 输出 |
| 退出判据 | L3：真实校验器子命令 + 命令输出进 evidence；好样本 PASS、种红 FAIL |
| 失败路由 | 回 §4/§7 改 schema 或 CLI 形状 |
| 票号 | W0 |
| DoD 层 | **L3**（跨规则文档 / 配置 / 校验器三 seam） |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D1 / ADR-0005 | 放宽并行；允许第二编排运行时；漏派事故升级 | 新 ADR / 扩 verify |
| D5 形状核对 | 连续漏派事故 ≥2 | 评估硬事件必有 Command 机判 |
| 派发表行集 | 新支援角色或回流路径入清单 | 改 `dispatch_table` + 规则语义（同 change 或跟进 change） |

## 12. Landing Order

1. **W0**：`dispatch` 子命令骨架 + 命令表登记 + fixture PASS/FAIL  
2. **词汇表 / ADR-0005 / CONTEXT 对齐**（机制术语权威在 glossary；CONTEXT 摘要不另造义）  
3. **规则文档语义 + 配置清单行 + 执行文档操作**（调和既有草稿）  
4. **编排者边界 + 台账模板（若需）**  
5. **书面场景 2–3 + 双向样本证据 + 副本同步（授权后）**

## 13. 质量属性覆盖自查

- [x] 每个高优先级 QAS 有机制与 fitness check（§2）
- [x] 难回退决策有双候选 + ADR-0005（§3/§5）
- [x] 候选有可逆性与改选触发
- [x] 失败模式覆盖表外派发/缺字段/双源/漂移/误吞独立流程（§6）
- [x] 跨 seam → W0 L3（§10）
- [x] §0 S1–S5 无 stale 带入 G2
- [x] §14 主路径逻辑流已填

## 14. 主路径逻辑流（逐步）

| 步 | 输入 | 处理 / 不变量 | 输出 | 失败分支 |
|----|------|----------------|------|----------|
| 1 | 事件/状态摘要（支援或回流） | 读 `dispatch_table`；匹配 trigger/event | 命中行集（0..n） | 0 命中：记「未触发」advisory，不派支援 |
| 2 | 命中行集 | 取 priority 最小为生效；其余入待派 | 生效行 + 待派列表 | 表损坏/缺字段 → blocked 或修配置 |
| 3 | 生效行 | 主 Agent 写下一跳 Command（三字段） | workpad Command 行 | 缺字段禁止派发 |
| 4 | Command | preflight + reconcile 后串行派发 `expert` | 专家产物回流主 Agent | expert∉清单 / 表外 → FAIL；WIP>1 禁止 |
| 5 | 台账 + 配置 | `verify dispatch` | PASS/FAIL | FAIL → 不得宣称派发合规 |

## 15. 设计期探针（可选）

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| 命令表登记 | `python3 scripts/verify.py commands`（实现后） | `dispatch` 在子命令↔命令表双向差集为空 | 先改 WORKFLOW/命令表或 CLI |
| 形状 dry-run | `python3 scripts/verify.py dispatch` + fixture | 好 PASS / 种红 FAIL | 回 §7 schema |
