# Proposal: symphony-design-adoption — 把状态机语义、门禁质量与可观测性引入流水线

**Change**: `symphony-design-adoption`
**Status**: proposed
**Created**: 2026-09-14
**来源标注**: 机制借鉴自 OpenAI Symphony 项目的可移植设计（`elixir/AGENTS.md` 等），用本流水线既有语言重新表述；Symphony 不复用为代码依赖。

---

## Problem Statement

本流水线（6 阶段 + 12 专家 + 24 个内嵌技能）在文档层面已经成型，但它把「阶段串联」当成了状态机：
**阶段之间只有一句口头承诺，没有可校验的衔接**。以下缺陷都能在现有文件中直接指到证据。

### P1 QC 结论会静默失效（无 drift 检测）

Phase 2 的 `project-manager-senior` 对 spec 出 `pass`，结论只存在于报告文字里。
之后任何一次回流（Phase 3 发现 seam 不对 → `return-to-phase-1`；或 Phase 1 自行修订 spec）
都会改动 `openspec/changes/{name}/specs/`，而**没有任何机制把改动和已经作废的 QC 结论关联起来**。
结果：一份未被 QC 审过的新 spec 带着旧 `pass` 放行进入 Phase 3，流程"看起来"合规。
同理，Phase 4 审查通过后若实现改动（哪怕一行），审查结论也静默失效。

### P2 config.yaml 引用了 5 个不存在的技能，无人拦截

`openspec/config.yaml` 的 `skills:` 段（第 54–62 行）仍指向 `need-explorer`、`spec-writer`、
`contract-builder`、`plan-qc`、`build-executor`；第 12–14 行的阶段注释同样使用这批名字。
而 `AGENTS.md`「Matt Pocock Skills」表格明确写着这些幽灵引用已被
`research` / `to-spec` / `to-tickets` / `implement` 替换。
`.opencode/skills/` 下不存在这 5 个目录 —— 也就是说配置与文件系统**已经矛盾**，
但流水线没有任何一处会在启动前发现它，只会在运行中表现为"技能加载不到"的含糊失败。

### P3 config.yaml 的产物路径与实际目录不符

- `artifacts.spec.path: specs/`（第 27 行）—— 实际是 `openspec/specs/`（见 `docs/agents/domain.md`）。
  > **勘误（2026-09-14，Phase 2 质检 B5 修复）**：此处"实际是"的断言指代有误。`openspec/specs/` 是**共享规约目录**（Phase 5 同步目标）；Phase 1 的规约产物落在**变更局部规约目录**（见 `WORKFLOW.md` Phase 1 产物段）。配置清单应分别声明这两个位置，真值判据见 `design.md` §设计裁决 问题 8。
- `archive.path: changes/archive/`（第 47 行）—— 实际是 `openspec/changes/archive/`（见 `WORKFLOW.md` Phase 5）。
- `artifacts.contract.path: execution-contract`、`qc-report.md`、`review-report.md` 同样缺少
  `openspec/changes/{name}/` 前缀，而 `WORKFLOW.md` Phase 1/2/4 明确把产物放在 change 目录下。

### P4 三份流程文档大量重复，且数字已经互相打架

`AGENTS.md`、`WORKFLOW.md`、`README.md` 各自完整复述了一遍 6 阶段流程、专家配对表与技能清单。
重复的直接代价是漂移已经发生：
- 三份文档都写「19 个技能 / 19 个流水线技能」（`AGENTS.md:312`、`WORKFLOW.md:374`、`README.md:83`），
  而 `.opencode/skills/` 下实际有 **24 个技能目录**（19 个上游内嵌 + 5 个 `openspec-*`，
  见 `.opencode/skills/UPSTREAM.md`）。
- Phase 3 的技能在 `AGENTS.md`/`WORKFLOW.md` 是 `tdd + implement`，在 `config.yaml` 是
  `tdd + build-executor`（幽灵）。
读者无法判断哪一份是权威，改一处必须记得改三处。

### P5 三个专家文件的人设残留与其自身边界冲突

- `.opencode/agents/agents-orchestrator.md:309` 把「engineering-senior-developer」描述为
  「使用 Laravel/Livewire/FluxUI 的高级实现」，并把 268 个外部专家全量列在文件中。
- `.opencode/agents/project-manager-senior.md` 正文要求读 `ai/memory-bank/site-setup.md`（第 22 行）、
  把任务清单写到 `ai/memory-bank/tasks/`（第 30 行）、标注 FluxUI 组件与 Laravel/Livewire 集成（第 38–39 行）、
  产出 `resources/views/home.blade.php`（第 77 行）与 `flux:navbar`（第 89 行）、
  图片来源用 Unsplash（第 100 行）、跑 `qa-playwright-capture.sh`（第 101 行）。
  ——而该文件末尾的边界段写明此角色**只出 Phase 2 质检报告，禁止重新设计或产出任务清单**。正文与边界直接对打。
- `.opencode/agents/testing-reality-checker.md:41–48` 的「强制性流程」是
  `ls -la resources/views/`、grep `luxury|premium|glass|morphism`、跑 `qa-playwright-capture.sh`，
  与「Bug 诊断（复现 → 假设 → 验证）」的角色定义无关。

这不只是可读性问题：模糊人设会稀释 Agent 匹配命中率，让 subagent 把不属于自己阶段的动作当真。

### P6 缺少 blocked 这个概念

某个 subagent 需要权限、密钥或只有用户能提供的信息时，当前只有两种出路：
硬着头皮猜（污染产物），或在自由文本里含糊反馈（主 Agent 无法据此行动）。
`review-report` / `qc-report` / 诊断单都是文件，没有"缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作"的固定形状。

### P7 门禁没有分级，也没有超时预算

Phase 2 QC 失败必须退回（阻断），架构体检失败只应记录（不阻断），
但三者目前在文档中写法一致，没有 fatal / advisory 标注。
同时没有任何阶段有超时预算：一个 subagent 挂起时，主 Agent 没有约定的时间点去判定"卡住了"。

### P8 返工只有一种粒度

现在退回只有「return-to-phase-1 / return-to-phase-3」一种明确写法。
实际上返工有两类：**同一目标上的微调**（保留已完成的调查，续跑）与**方向性重做**（废弃旧产物，重新 kickoff）。
混为一谈的直接后果是：微调时 subagent 重做全部调查（浪费），
或重做时 subagent 复用已经作废的旧结论（污染）。执行契约里的 ticket 也没有 attempt 号，无法向返工者传达"这是第几次、要不要重做"。

### P9 没有 workpad 纪律

`.superpowers/progress.md` 是一张全局表（无 per-change 文件），`.superpowers/sdd/progress.md` 是按 change 的模板，
但两者都没有：环境戳（在哪台机器、哪个路径、哪个版本上跑的）、结构化字段
（change/phase/agent/ticket/attempt）、以及**记录执行中真实困惑**的固定段落。
也没有任何规则禁止 subagent 另发一份"总结文件"——一旦发生，台账就分叉，后续 reconcile 无从谈起。

### P10 审查意见可以被静默忽略

Phase 4 出双轴报告（含 inline 意见），但没有任何纪律要求 Phase 3 在**改代码之前**逐条表态
（accept / clarify / justified pushback）。实现者可以先改一部分，然后声称"已修复"，被忽略的意见无痕迹。

### P11 实现可以悄悄偏离 spec

没有任何条款说明 spec 与实现冲突时谁说了算，也没有要求语义变化必须在同一 change 内回写 spec。
Phase 4 的 Spec 轴能抓到"spec 要求 X 但实现了 Y"，但抓不到"实现引入了一个 spec 没写、但更好用的语义"这类演进。

---

## Proposed Solution

按「状态机语义 → 门禁质量 → 可观测性 → 文档配置治理 → 词汇表与契约原则」五层引入，
每层都落到具体文件与具体规则，不改动流水线的阶段划分与四条铁律。

**A. 状态机语义（capability: state-machine-semantics）**

- **A1 reconcile-before-dispatch**：每个阶段启动前，比对「本次读到的上游产物内容」与「上游门禁通过时记录的内容哈希」。
  不等即判定 **drift**，上游门禁结论作废，必须先退回重过该门禁，才允许派发本阶段。
  基于 `content hash`（见 ADR-0001：本仓库不是 git 仓库，`git rev-parse` 不可用，提交号方案不成立）。
  门禁通过时必须把当时产物的哈希写进 workpad。
- **A2 blocked 作为一等状态**：subagent 缺权限 / 密钥 / 关键信息时进入 `blocked`，
  必须产出三段式 brief（**缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作**）；
  `blocked` 不是返工、不是失败重试，流水线停在当前阶段等人类输入。
- **A3 两种返工模式**：`微调回流`（带 `attempt` 计数续跑；prompt 明确写"从当前状态续做，不要重做已完成的调查"）
  与 `推倒重来`（完整方法重置；废弃旧产物、重新 kickoff、`attempt` 归 1）。
  每个 return 结论必须声明属于哪一种。
- **A4 attempt 进入执行契约**：Phase 1 产出的 ticket 携带 `attempt` 号，Phase 3 按 attempt 注入正确的 prompt 语义。

**B. 门禁质量（capability: gate-quality）**

- **B1 preflight 校验**：每个阶段启动前校验三件事 —— `config.yaml` 引用的技能在 `.opencode/skills/` 存在、
  路由到的 agent 在 `.opencode/agents/` 存在、上游产物文件存在且非空。
  任一不过 → **拦截并停在当前阶段**（不崩溃、不跳过、不硬着头皮上）。这一条直接消灭 P2 那类幽灵引用。
- **B2 门禁分级 + 超时预算**：每个门禁标注 `fatal`（失败阻断，如 Phase 2 QC、Phase 4 审查）或
  `advisory`（只记录，如架构体检、Confusions 内容质量），并配超时预算（phase timeout 与 per-ticket timeout）。
- **B3 Validation Matrix + Definition of Done 成为 spec 必需章节**：
  把 Phase 2 的「可测试性」从主观判断变成机械核对（每条需求 ↔ 验证方式 ↔ 由谁在哪个阶段验证）。
- **B4 审查意见逐条表态**：Phase 4 每条意见（含 inline）在 Phase 3 必须三选一 ——
  `accept` / `clarify` / `justified pushback`，且**改代码之前先声明所采取的模式**。

**C. 可观测性（capability: progress-observability）**

- **C1 单一持久 workpad**：每个 change 恰好一份台账，只编辑不新建（禁止另发总结 / 汇报文件）；
  开工前先 reconcile 台账（勾掉已完成、修正计划、确认验收标准仍成立）；
  顶部有环境戳 `<host>:<abs-path>@<revision>`（见 ADR-0001 的 revision 回退方案）；
  底部固定 `### Confusions` 段记录执行中的真实困惑；临时性验证改动必须记录并回滚。
- **C2 进度条目结构化字段**：每条记录带 `change` / `phase` / `agent` / `ticket` / `attempt`，使一个 change 可端到端追溯。

**D. 文档与配置治理（capability: doc-config-governance）**

- **D1 文档单一所有权**：`AGENTS.md` = 路由表 + 规则（谁做什么）；`WORKFLOW.md` = 阶段执行细节（怎么做）；
  `README.md` = 上手引导（不重复流程细节）。见 ADR-0003。
- **D2 修复 `openspec/config.yaml`**：删除 5 个幽灵技能引用（换成现行技能名）、修正 `artifacts.*` 与 `archive.path`
  为真实路径、补齐门禁分级与超时预算字段。
- **D3 清理 3 个专家文件的人设残留**：`agents-orchestrator.md`、`project-manager-senior.md`、
  `testing-reality-checker.md` 只保留与本流水线相关的角色描述。

**E. 契约原则（capability: glossary-and-contract-precedence）**

- **E1 SPEC 优先于实现**：实现可以是 spec 的超集，但不得与 spec 冲突；若语义变化，必须在同一个 change 内更新 spec。
- **F1 词汇表归属**：流水线自身词汇（workpad / preflight / reconcile / blocked / attempt / gate / drift 等）
  与目标项目的 `CONTEXT.md` 分离，落在新建的 `docs/glossary.md`。见 ADR-0004。

---

## Capabilities

| # | Capability | 覆盖范围 | 主要落点 |
|---|-----------|---------|---------|
| 1 | `state-machine-semantics` | A1–A4 | `AGENTS.md` 铁律/路由、`WORKFLOW.md` 阶段步骤、`docs/glossary.md`、workpad 模板、execution contract 字段 |
| 2 | `gate-quality` | B1–B4 | `WORKFLOW.md` 阶段门禁段、`AGENTS.md` 规则段、`config.yaml` gates 段、9 个出报告的专家边界段 |
| 3 | `progress-observability` | C1–C2 | `.superpowers/progress.md`、`.superpowers/sdd/progress.md`、`.superpowers/sdd/task-brief-template.md` |
| 4 | `doc-config-governance` | D1–D3 | `AGENTS.md` / `WORKFLOW.md` / `README.md` 去重分工、`openspec/config.yaml`、3 个专家文件 |
| 5 | `glossary-and-contract-precedence` | E1, F1 | `docs/glossary.md`（本次已建）、`AGENTS.md` Configuration 段、`CONTEXT.md`（保持不动） |

**不在本 change 内**：`openspec/changes/symphony-design-adoption/design.md` 与 `tasks.md`
（属 Phase 1 的 `to-spec` / `to-tickets` 产物）；`openspec/specs/` 与 `openspec/changes/archive/` 的新建（Phase 5 职责）。

---

## Impact Analysis

### 受影响文件（Phase 3 实现时修改，本次不修改）

**流水线文档（D1 重灾区：三份重复 → 单一所有权）**
- `/Users/amireux/Documents/project/openspec-workflow/AGENTS.md` — 权威：路由表 + 规则。
  新增门禁分级表（B2）、reconcile/blocked 作为铁律的落地条款（A1/A2）、
  返工模式路由（A3）、preflight 拦截规则（B1）、SPEC 优先条款（E1）、指向 `docs/glossary.md` 的入口。
  移除与 `WORKFLOW.md` 重复的阶段执行细节。
- `/Users/amireux/Documents/project/openspec-workflow/WORKFLOW.md` — 权威：阶段执行细节。
  每个阶段增加 `preflight` / `reconcile` / `gate 分级 + 超时预算` / `blocked 出口` 四段；
  Phase 3 增加 attempt 续跑语义与审查意见表态纪律（B4）；Phase 4 增加表态检查项。
- `/Users/amireux/Documents/project/openspec-workflow/README.md` — 降为上手引导，
  删除重复的 6 阶段细节与技能/专家清单副本，改为指向 `AGENTS.md` / `WORKFLOW.md`。

**配置**
- `/Users/amireux/Documents/project/openspec-workflow/openspec/config.yaml` —
  `skills:` 段替换 5 个幽灵技能（54/56/57/59/62 行）；修正 `phases` 注释（12–14 行）；
  修正 `artifacts.spec.path`、`artifacts.contract.path`、`artifacts.qc-report.path`、`artifacts.review-report.path`、`archive.path`；
  新增 `gates:`（分级 + 超时预算）与 `contract.ticket_fields`（含 `attempt`）。

**专家 Agent（12 个文件的边界段需与门禁/状态语义对齐；其中 3 个另需清理人设残留）**
- `.opencode/agents/agents-orchestrator.md` — 清理 309 行附近的 Laravel/Livewire/FluxUI 与 268 专家清单；
  边界段补 reconcile 派发前置条件与 blocked 上报路径。
- `.opencode/agents/project-manager-senior.md` — 删除 `ai/memory-bank/*`、FluxUI/Laravel、`qa-playwright-capture.sh`
  等残留（22/30/38/39/77/89/100/101 行及模板段）；边界段补门禁分级与 Validation Matrix 核对职责。
- `.opencode/agents/testing-reality-checker.md` — 重写「强制性流程」为与 Bug 诊断角色一致的内容（41–48 行）；
  边界段补 blocked 三段式 brief 与回归验证职责。
- 其余 9 个专家文件（`product-manager.md`、`engineering-software-architect.md`、
  `engineering-frontend-developer.md`、`engineering-backend-architect.md`、`engineering-git-workflow-master.md`、
  `engineering-code-reviewer.md`、`engineering-technical-writer.md`、`testing-api-tester.md`、
  `testing-performance-benchmarker.md`）— 边界段补：本阶段门禁分级、blocked 出口、返工模式声明义务。

**台账与契约模板**
- `.superpowers/progress.md` — 加环境戳、门禁哈希列、退回模式列。
- `.superpowers/sdd/progress.md` — 改为单一持久 workpad 模板：环境戳、结构化字段、`### Confusions` 段、只编辑不新建规则。
- `.superpowers/sdd/task-brief-template.md` — 加 attempt 号与 blocked 三段式 brief 段。

**本次已交付（Phase 0 产物，不再修改）**
- `openspec/changes/symphony-design-adoption/.openspec.yaml`、`proposal.md`（本文件）、
  `docs/glossary.md`、`docs/adr/0001`–`0004`。

> **勘误（2026-09-14，Phase 2 质检 B4 修复，经主 Agent 授权）**：上一条的"不再修改"对
> `docs/glossary.md` 的 `workpad 环境戳` 条目**开一个最小例外** —— 该条目 `<revision>` 的触发条件措辞
> （原文"本仓库无 git 历史时取字面量 `nogit`"）与本 change 引入的 `reconcile` 哈希规则互斥，
> 导致派生标记的字符串比较恒真（防再漂移失效）。已在该条目内做**最小受控修订**：改为"关键文档集不可读时回退 `nogit`；
> **不依赖 git**"。**不新增术语、不改动其他条目**；修订记录见 `design.md` §受控修订记录。
> 其余 Phase 0 产物（`.openspec.yaml`、本 proposal、`docs/adr/0001`–`0004`）仍不修改。
> **本注记不改变提案的范围与条款** —— A–F 条款、Capabilities 表与 Impact Analysis 均逐字未变；它只更正一句错误真值（P3 的"实际是"指代，见上方勘误），并记录一处经授权的单条词汇表澄清。

**明确不修改**
- `/Users/amireux/Documents/project/openspec-workflow/CONTEXT.md` — 保持为目标项目模板，不写入流水线词汇（理由见 ADR-0004）。
- `.opencode/skills/**` — 24 个技能是上游快照（`.opencode/skills/UPSTREAM.md`，commit `9fb0161`），
  本地改写会造成升级冲突。契约新字段（attempt 等）定义在流水线文档与 `config.yaml`，而非改技能正文。

### 风险

| 风险 | 可能性 | 影响 | 缓解 |
|------|-------|------|------|
| 改动面横跨 3 份文档 + 12 个专家 + 3 个台账模板 + config，单次 change 难以审查 | 高 | 中 | 按 capability 切分 ticket（5 个 capability → 依赖序垂直切片），每个 ticket 只碰一类文件；Phase 4 按 capability 分批审 |
| reconcile 的哈希记录点若漏记，A1 会退化为"永远判定 drift" | 中 | 高 | 把"门禁通过时写哈希"列为该阶段门禁的 exit criteria（缺哈希即门禁不通过），preflight 同时校验哈希存在 |
| 本仓库不是 git 仓库，`git rev-parse` 不可用，环境戳的 `<short-sha>` 无法直接取 | 已确认 | 中 | ADR-0001 规定 revision 回退为「关键文档内容哈希的短前缀」，或字面量 `nogit`；不得依赖 git |
| blocked 被滥用为"逃避困难任务"的出口 | 中 | 中 | 三段式 brief 必须指名缺失项与具体人类动作；若可在记录假设的前提下继续，则禁止 blocked（写入 WORKFLOW.md） |
| 文档去重时误删仍被引用的内容（如 19 个技能清单） | 中 | 中 | 去重前先确定权威落点（`AGENTS.md` 技能表）；`README.md` / `WORKFLOW.md` 改为链接而非复制 |
| skill 数量口径（19 / 24 / 25）在去重后仍有歧义 | 中 | 低 | 由 Phase 1 spec 给出唯一定义（上游内嵌 19 + `openspec-*` 5 = 24），并在三处统一引用该口径 |

---

## Alternative Approaches Considered

### 已评估并明确排除的 Symphony 设计

| 被排除的设计 | 排除理由 |
|-------------|---------|
| 内存态调度 / 无数据库 | 本流水线是**人机同步**流程，产物是文件（spec、contract、报告、workpad），状态必须能被人直接读、直接在 git diff 里审。进程内存态一结束就没了，等于放弃可追溯性。 |
| 自动审批与自主合并 PR | 直接违反第一性约束「裁判不修理工」与「单一对外入口」：门禁结论必须回流主 Agent 由人确认。人机同步流程中，自主合并会绕开 Phase 5 的归档/同步纪律。 |
| 硬编码协议请求 id | Symphony 用于跨服务调用去重；本流水线的"请求"是一次 ticket 派发，去重靠 workpad 的 attempt + ticket 字段即可，引入协议 id 是无收益的复杂度。 |
| `*_for_test` 函数导出到生产模块 | 违反本流水线既有纪律（Phase 3 边界：「不测私有方法」「通过 seam 测试」）。 |
| 2000 行 god module | 与「删除测试 / 深模块 / 小接口面积」的 Phase 1 设计要求直接冲突。 |
| 指数退避与 stall 看门狗 | 为无人值守系统设计。本流水线是人在环中，挂起时正确行为是 **blocked + 三段式 brief**（A2）与人来决策，而不是自动重试放大成本；超时预算（B2）取"报告并停下"语义，不取"自动重试"语义。 |

### 本次采纳范围内的备选方案

| 决策点 | 采纳方案 | 被否方案 | 否掉的理由 |
|-------|---------|---------|-----------|
| 上游漂移检测基准 | 内容哈希 + 门禁时记录（A1 / ADR-0001） | ① 维持现状（信任结论）② 产物不可变 + 任何修改另开 change | ① 已造成 P1 的静默失效；② 文件级不可变在本仓库无法强制执行 |
| 返工粒度 | 微调回流 / 推倒重来两种，显式声明（A3） | 维持单一「退回 Phase N」 | 单一粒度让微调重做全部调查、让重做复用作废结论 |
| 门禁失败语义 | fatal / advisory 分级 + 超时预算（B2） | 全部门禁一律阻断 | 架构体检、Confusions 质量这类失败阻断会让人无谓等待，反而促使"跳过" |
| 文档治理 | 三份文档单一所有权（D1 / ADR-0003） | ① 维持三份重复 ② 合并为单一巨型文档 | ① 漂移已发生（19 vs 24）；② 巨型文档让"上手引导"与"执行细节"两类读者互相干扰 |
| 流水线词汇归宿 | 新建 `docs/glossary.md`（F1 / ADR-0004） | ① 写入 `CONTEXT.md` ② 在 `AGENTS.md` 内增设词汇章节 | ① 会污染目标项目模板（内容是占位符「_(你的领域在这里)_」）；② 使权威为"路由 + 规则"的 AGENTS.md 变成混杂文档，违背 D1 |
| 幽灵技能处理 | 修 `config.yaml` + 用 preflight 机械拦截（B1 + D2） | 只靠人工 review 记得检查 | 人工检查正是 P2 已经失败的机制；必须机械化 |
