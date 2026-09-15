# Execution Contract: symphony-design-adoption

**Change**: `symphony-design-adoption`
**Status**: ready-for-agent
**Owner**: Phase 1 `engineering-software-architect`（`to-tickets` 产物）
**执行者**: Phase 3 实现专家（`engineering-backend-architect` / `engineering-frontend-developer`，按切片性质选择）
**输入**: 本 change 的提案（范围权威）、设计说明（Seam 与算法裁决）、5 份规约（`specs/<capability>/spec.md`，含 Validation Matrix 与 Definition of Done）
**词汇**: 全文使用词汇表（机制术语）与领域模板（领域与技术术语）

---

## 0. 切片说明（为什么这样切）

**本变更中「垂直切片」的含义**：一条规则**从权威定义到运行时生效的端到端贯通**，即单张 ticket 内同时落地 ——

1. **权威定义**（词汇表 / 规则文档的规则段）
2. **操作性步骤**（执行文档的阶段步骤与出口）
3. **可观测字段**（台账模板 / 简报模板 / 配置清单字段）
4. **机械核对项**（该 capability 的 Validation Matrix 行）

横向切法（"先改完所有文档的 A 段，再改所有文档的 B 段"或"先改文档，运行时以后再同步"）会让每张 ticket 都无法独立验证：
规则的定义、执行步骤与核对项不在同一张 ticket 内闭合，审查者无法判断"这条规则是否真的生效"。

**例外与集成切片**：本变更的"运行时协议副本"是规则的**编译产物**，它同时依赖 5 条规则的全部定义，因此
它落在**最后的集成切片**上（T08），并再接一张**集成验收切片**（T09）一次性承诺"运行时生效"这一 green。
这是 `to-tickets` 对"各批次无法各自保持 green 时，让其共享最终 integrate-and-verify ticket"这一例外条款的直接应用。
在此之前，各切片的 green = **规则定义自洽 + 可机械核对**。

**文件编辑冲突的串行化（Phase 2 质检 B3 修复）**：多张 ticket 都要编辑"规则文档 / 执行文档"，因此 blocking edges 按**文件不相交**原则排布，保证同一时刻只有一张 ticket 在编辑同一文件。文件归属划分：

| ticket | 编辑的文件集合 |
|--------|---------------|
| T01 | `AGENTS.md` + `WORKFLOW.md` + `README.md` |
| T02 / T03 | `AGENTS.md` + `WORKFLOW.md`（+ T03 另含台账模板、简报模板与 `config.yaml` 的字段段） |
| T04 | `AGENTS.md` + `WORKFLOW.md` + `openspec/config.yaml` 的 `gates:` 段（**T06 随后接手同一文件的其余修正**；两张 ticket 串行，T06 被 T04 阻塞，故不并发） |
| T05 | `AGENTS.md` + `WORKFLOW.md` + **台账模板（`.superpowers/sdd/progress.md`）** + 台账总表（`.superpowers/progress.md`） + 简报模板（`.superpowers/sdd/task-brief-template.md`） → **被 T04 阻塞**（否则与 T04 并发编辑同一批段落）。**归属补充（G2 重过 🔴N1）**：台账模板的时间戳**四条**填写要求属本 ticket（该义务在 G2 重过时新增，由本 ticket 的承接轮落地） |
| T06 | **仅** `openspec/config.yaml` → 与 T05 不相交，可与 T05 并行 |
| T07 | **仅** `.opencode/agents/*.md` → 与 T05 / T06 不相交，可与二者并行 |
| T08 | **仅**两份 `sdd/SKILL.md`（仓库外） |

**frontier（可立即开始）**：T01。

```
T01 ──► T02 ──► T03 ──► T04 ──┬──► T05 ──────────┐
                              │                   │
                              ├──► T06 ──────────┤
                              │                   ├──► T08 ──► T09
                              └──► T07 ──────────┘
```

**blocking edges 清单（可机械核对，共 14 条边）**

| ticket | Blocked by |
|--------|-----------|
| T01 | — （frontier） |
| T02 | T01 |
| T03 | T01, T02 |
| T04 | T03 |
| T05 | T03, T04 |
| T06 | T04 |
| T07 | T03, T04 |
| T08 | T04, T05, T06, T07 |
| T09 | T08 |

> 注1：`T05 → T07` **不是**一条边（T07 的阻塞集为 {T03, T04}）。两者文件集合不相交，可并行。
> 注2：上图为**传递简化的主干图**（未画 T01→T03、T03→T05、T03→T07 等传递边）。**阻塞判定以边表为准**，图仅用于速读。

---

## T01 — 权威落点与口径统一（prefactor）

**What it delivers**
解决漂移的**根因**：三份流程文档各自"拥有一点点真相"。本 ticket 先建立"哪句话归哪份文档"的判据与唯一数量口径，使后续所有切片不必再记得"改三处"。这是本变更的 `make the change easy` 步骤。

**Blocked by:** None — can start immediately

**Status:** ready-for-agent

**attempt:** 0

**implementation notes（文件级映射，仅本文件与设计说明允许出现路径）**
- `AGENTS.md` — 头部加"本文件权威范围 + 判定规则（决策性内容）"段；技能清单改为唯一权威落点；技能数量表述统一为 24（19 上游内嵌 + 5 OpenSpec 自带）；**删除逐阶段的执行步骤清单**（属"怎么做"），改为链接 `WORKFLOW.md`。
- `WORKFLOW.md` — 头部加"本文件权威范围（操作性内容）"段；**删除决策性结论的副本**（门禁分级结论表、专家与技能清单副本），改为链接 `AGENTS.md`；技能数量表述统一口径或改为带限定词的"19 个上游内嵌技能"。
- `README.md` — 头部加"本文件权威范围（上手引导）"段；删除重复的 6 阶段细节、专家配对表副本、技能清单副本，改为最短路径 + 链接。
- `.opencode/skills/**` — **不修改**（含 `UPSTREAM.md`，它在技能库目录内）。
- **不做**：不新增"技能库本地偏差登记"段落（Phase 2 质检 N7 裁定：删除该机制，见设计说明 §补充裁决 问题 9）。

**Acceptance criteria**
- [ ] 三份文档各自含权威范围声明与判定规则（决策 / 操作 / 上手），可被机械检索到。
- [ ] 技能数量表述在三份文档统一为「24 个技能（19 上游内嵌 + 5 OpenSpec 自带）」或允许清单内的表述；**允许清单法判据**：按"数字 + 个 + 20 字符内出现'技能'"扫描片段，清单外片段命中数 = 0（清单仅含「24 个技能」「19 个上游内嵌技能」「5 个 OpenSpec 自带技能」；`19 个内嵌技能` / `19 个流水线技能` / `19 个方法论技能` 均属清单外，必须改掉 —— N3 修复）。
- [ ] `README.md` 不再包含阶段执行细节与专家/技能清单副本（只有最短路径 + 链接）。
- [ ] `AGENTS.md` **不含**逐阶段执行步骤清单（Phase 0–5 的步骤序列）；`WORKFLOW.md` **不含**门禁分级结论表与专家/技能清单副本 —— 两处均改为链接。
- [ ] `AGENTS.md` 中不存在"本地偏差登记"段落（该机制已按 N7 裁定删除）。
- [ ] 技能库目录内文件改动为空差异（无 git 时用改动前后比对）。
- [ ] 阶段数 / 阶段名 / 阶段执行细节 / 专家数 / 技能数 / 门禁分级 / 超时值 七个事实各只有一个"定义型"出现位置（其余为链接）。

---

## T02 — 词汇表入口与 SPEC 优先条款

**What it delivers**
让"机制术语去哪查"与"谁说了算"两件事有权威落点，并把检查项落到 Phase 1 自查与 Phase 2 复核。

**Blocked by:** T01

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- `AGENTS.md` — Configuration 段加指向 `docs/glossary.md` 的入口；规则段加 SPEC 优先四条（超集允许 / 冲突禁止 / 同 change 回写 / 回写触发上游门禁作废）与裁决优先级三条（规约集 > 实现；词汇表与决策记录集 > 单份规约用词；提案 = 范围权威）。
- `WORKFLOW.md` — Phase 1 步骤段加"新术语入表自查"；Phase 2 检查项加"术语入表复核（advisory，必须记录结论）"。
- `docs/glossary.md` — 入口与切分规则已在 Phase 1/0 就位；本 ticket **不改** 该文件（除核对）。注意：该文件在本 change 内已按主 Agent 授权接受**两次受控澄清** ——「登记 #1」`workpad 环境戳` 条目的 `nogit` 触发条件（B4）、「登记 #2」顶部补入三分切分规则与受控澄清例外条款（Phase 4 审查 Spec 轴 R-11）；两次均登记于设计说明的「受控修订记录」。本 ticket 只核对"无未授权/未登记的改动"。若实现期间引入新术语或改义既有术语，须在同一 change 内回写并保持"不新增投机性机制词"。

**Acceptance criteria**
- [ ] `AGENTS.md` 配置入口段含指向词汇表的入口。
- [ ] SPEC 优先四条与裁决优先级三条均可被关键词检索到。
- [ ] `WORKFLOW.md` Phase 1 含自查项；Phase 2 清单含复核项且明确标注 advisory 与"必须记录结论"。
- [ ] 词汇表除经受控澄清的条目与顶部说明段外，术语条目正文与 `_Avoid_` 反例清单未被增删（**注**：`docs/glossary.md` 其后另经受控澄清「顶部三分 + 例外条款」，已由主 Agent 授权并在设计说明「受控修订记录 #2」登记 —— 本 AC 只判"无未授权/未登记的改动"，不要求文件字节不变）；若新增/改义条目，已含 `_Avoid_` 反例清单。
- [ ] 领域模板 `CONTEXT.md` 未被写入任何机制术语（改动为空差异）。

---

## T03 — 状态机语义贯穿（reconcile / 基准哈希 / blocked / 返工模式 / attempt）

**What it delivers**
把"阶段串联"升级为可校验的状态机：派发前 reconcile 上游产物哈希，门禁通过必写基准哈希，缺信息走 blocked，返工区分两种模式并带 attempt。对应规约 `state-machine-semantics`。

**Blocked by:** T01, T02

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- `AGENTS.md` — 铁律段落 reconcile / blocked 的约束力；路由规则段落返工模式判定权四级与"缺模式字段的报告不成立"；写入权分工（门禁记录行仅主 Agent）—— 此处只写**规则层**的写入权分工，专家定义集侧的对应句子由 **T07** 承载。
- `WORKFLOW.md` — 每阶段步骤段以「阶段进入协议」开头（preflight → reconcile → 派发）；每阶段 exit criteria 加"写入基准哈希"；补 **reconcile 三分支语义**（相等 → 放行；不等 → drift；台账无对应门禁记录行 → 按 drift 处理）与 drift 五步路由；Phase 3 加 attempt 注入语义（`1` = kickoff；`>1` 且微调回流 = 续做并显式写"不要重做已完成的调查"）。
- `docs/glossary.md` — 核对 workpad / 单一权威状态 / reconcile-before-dispatch / reconcile 基准哈希 / drift / blocked / attempt / 微调回流 / 推倒重来 条目齐备且含反例清单（缺则同 change 内补齐）。**该文件是 Phase 0 产物，仅允许"受控澄清"（不新增术语、不改其他条目），且必须按设计说明 §受控修订记录登记**。
- `openspec/config.yaml` — `contract.ticket_fields` 声明必填字段含 `attempt` 与 `Status`。
- `.superpowers/sdd/progress.md` — 落地门禁记录行的列（含 `baseline-hash` 与 `mode`）。
- `.superpowers/sdd/task-brief-template.md` — 加 `attempt` 字段与 blocked 三段式段。
- **不做**：不编辑 `.opencode/agents/*.md`（专家定义集的全部编辑集中在 T07，避免与其并发编辑）。

**Acceptance criteria**
- [ ] `WORKFLOW.md` 6 个阶段的进入段均为 preflight → reconcile → 派发；无旁路派发表述。
- [ ] `WORKFLOW.md` 含 reconcile 三分支语义，且"台账无对应门禁记录行 ⇒ 按 drift 处理"可检索到。
- [ ] 每个 fatal 门禁的 exit criteria 含"写入基准哈希"条目；缺失即视为未完成。
- [ ] 基准哈希的覆盖集 / 算法 / 记录位置 / 写入者 / 时机在规则层有唯一定义，且算法可按文复算（规范化五条 + 聚合方式 + 12 位截断）。
- [ ] drift 的五步路由在规则层与执行层表述一致，无自由裁量词（"视情况""一般"等）。
- [ ] blocked 三段式 brief 形状进入**简报模板**；"有假设可继续则禁止 blocked"在执行文档可检索到。（专家定义集侧的对应句子由 T07 交付，见 T07 AC。）
- [ ] 返工模式判定权四级（裁判声明必填 / 主 Agent 最终 / 接收方无权 / 用户可推翻）写入 `AGENTS.md` 路由规则段。
- [ ] attempt 计数语义（微调回流递增 / 推倒重来归 1）与 prompt 注入语义在执行文档可检索到。
- [ ] `config.yaml` 声明契约必填字段含 `attempt`；台账模板门禁记录列含 `baseline-hash` 与 `mode`。
- [ ] 本 ticket 未编辑 `.opencode/agents/*.md`（改动文件集合与 implementation notes 一致）。

---

## T04 — 门禁质量贯穿（preflight / 分级 / 超时预算 / spec 必需章节 / 意见表态）

**What it delivers**
让门禁从"一句口头结论"变成有分级、有预算、有机械核对项的判定点；并把"spec 必须含 Validation Matrix 与 DoD"与"审查意见逐条表态"落成纪律。对应规约 `gate-quality`。

**Blocked by:** T03

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- `AGENTS.md` — 加门禁分级规则（fatal / advisory 的判定规则与适用范围）；路由表加"preflight 任一不过 ⇒ 拦截并停在当前阶段"；Phase 2 检查清单加**四项**机械核对项（Validation Matrix 格式、DoD 格式、**R↔V 覆盖差集为空**、规约集内不得出现路径与代码片段）。
- `WORKFLOW.md` — 每阶段补 `preflight` / `reconcile` 引用 / `门禁分级 + 超时预算` / `blocked 出口` 四段；写"超时后报告并停下，不自动重试 / 不自动延长"、"blocked 不计入 phase timeout"、**per-ticket 预算的覆盖规则**；Phase 3 加"审查意见三选一表态、改代码之前先声明"；Phase 4 加表态完整性核对；**补齐产物段路径**：(a) Phase 2 质检报告与 Phase 4 审查报告的完整路径（当前只有文件名），(b) **Phase 5 产物段写出共享规约目录的完整路径** —— 二者都是配置清单对应条目的对照物（依设计说明 §补充裁决 问题 8）。
- `openspec/config.yaml` — `gates:` 段（分级 + 被审产物集 + phase timeout；仅逐 ticket 阶段的 per-ticket timeout）。
- **不做**：不编辑 `.opencode/agents/*.md`（专家定义集侧的表态纪律句子由 T07 交付）。

**Acceptance criteria**
- [ ] `WORKFLOW.md` 每阶段含 preflight 三项（技能存在 / agent 存在 / 上游产物非空）与"拦截并停在当前阶段"表述。
- [ ] fatal / advisory 判定规则在 `AGENTS.md` 可检索；fatal 覆盖 5 个阶段门禁，advisory 覆盖体检 / Confusions / 术语入表三类；且无"空被审产物集"的门禁条目（Phase 1 不单设门禁，其验收由 G2 承担）。
- [ ] `config.yaml` 的 `gates:` 段每个门禁分级 ∈ {fatal, advisory}，无未分级项；每个门禁有 phase timeout，逐 ticket 推进的阶段另有 per-ticket timeout。
- [ ] 超时语义（报告并停下、不自动重试、blocked 不计入）与 per-ticket 覆盖规则在执行文档可检索到。
- [ ] Phase 2 清单含 Validation Matrix 格式、DoD 格式、**R↔V 覆盖差集为空**、"规约集内不得出现文件路径与代码片段"四项核对项，其中前三项与第四项均为 fatal。
- [ ] `WORKFLOW.md` 的 Phase 2 / Phase 4 产物段含质检报告与审查报告的**完整产物路径**，且 **Phase 5 产物段含共享规约目录的完整路径**（三者均可被配置清单逐条比对；对照物来源依 `doc-config-governance` R3.3 = 执行文档产物段，本 ticket 负责把它补齐）。
- [ ] Phase 3 含"改代码之前先声明表态"；Phase 4 含"未表态的意见视为未处理"。
- [ ] 本 change 的 5 份规约示范了 R4 格式（六列矩阵 + R↔V ID 方案 + DoD 三条固定条目）—— 已由 Phase 1 交付，本 ticket 只核对不改写。
- [ ] 本 ticket 未编辑 `.opencode/agents/*.md`。

---

## T05 — 可观测性贯穿（单一 workpad 纪律与结构化字段）

**What it delivers**
把"现在是什么状态"收敛到唯一读点：每个 change 恰好一份台账，带环境戳、结构化字段与 Confusions 段。对应规约 `progress-observability`。

**Blocked by:** T03, T04

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- **per-ticket 超时预算声明**：90 min（宽粒度切片：跨 5 个文件 + 2 类台账模板；依 `gate-quality` R3 的 per-ticket 覆盖规则在此声明，不得隐式放宽）。
- `.superpowers/sdd/progress.md` — 重写为**单一持久 workpad 模板**：环境戳固定一行 + `target` 字段 + 门禁记录表 + 结构化进度条目（change/phase/agent/ticket/attempt）+ `### Confusions` 段 + "只编辑不新建 / 禁止另发总结文件"的填写说明。
- `.superpowers/progress.md` — 降级为跨 change 索引：新增列（基准哈希 / 退回模式），并写明"派生视图，与 workpad 冲突时以 workpad 为准"。
- `.superpowers/sdd/task-brief-template.md` — 加 attempt 与 blocked 三段式（T03 已加字段；本 ticket 负责**文本定稿**，两 ticket 串行执行故无并发写入）。
- `WORKFLOW.md` — 每阶段进入段加"开工前先 reconcile 台账"三步（勾掉已完成 / 修正计划 / 确认验收标准仍成立）与"临时性验证改动记录并回滚"。
- `AGENTS.md` — 写入权分工的**规则层**表述（门禁记录行仅主 Agent；进度与 Confusions 由派发中的专家，限自身 ticket 区段）。
- **不做**：不编辑 `.opencode/agents/*.md`（专家定义集侧的"仅可写自身 ticket 区段"句子由 **T07** 交付 —— Phase 2 质检 B2 修复：避免归属错位与其阻塞序倒置）。
- **归属补充（G2 重过 🔴N1 修复）**：`V3-R3-1` 要求的**时间戳四条填写要求**（真实写入 / 不晚于墙钟且与文本时序自洽 / 行序单调不减 / 越界给可复算依据；判据**不得依赖 `mtime`**）必须落进 `progress-observability` R3 与 **`.superpowers/sdd/progress.md`（台账模板）**。该模板属**本 ticket 的归属集合**（§0），该义务于 G2 重过时新增、本 ticket 已于 23:28 完成 ⇒ **由本 ticket 的承接轮落地**（承接轮 = 同一 ticket 的 `attempt` 递延续跑，或由主 Agent 另行派发的最小补正）。**实例台账**（`workpad.md`）的既有违例不属本 ticket：其唯一写者是主 Agent（门禁记录行与台账实例均由主 Agent 持有），由主 Agent 订正后交复核。

**Acceptance criteria**
- [ ] workpad 模板含环境戳固定一行；填写说明给出 `host` / `abs-path` / `revision` 的确定性取值规则与 `nogit` 回退（触发条件为"关键文档集不可读"，**不是**"无 git 历史"）。**`revision` 的说明句须逐字复制词汇表该句**（逐字符一致），算法细节另注来源（设计说明 §4.2）—— 避免 `progress-observability` AC4 / Test Strategy 3 的"字面一致"核对因措辞差异判不一致。
- [ ] `revision` 规则不依赖任何版本控制命令（检索确认无相关表述，且无"无 git 历史即取 `nogit`"的表述）。
- [ ] 进度条目含 change / phase / agent / ticket / attempt 五字段；门禁记录表含 gate-id / 被审产物集 / baseline-hash / 结论 / mode / attempt。
- [ ] **台账模板含时间戳四条填写要求**（真实写入 / 不晚于墙钟且与条目文本时序自洽 / 行序单调不减 / 越界给可复算依据），且显式声明**不以文件系统 `mtime` 作为判定依据** —— 机械核对：模板填写说明中「真实写入」「墙钟」「单调」「依据」「不以文件系统 mtime」均命中，且条款计数为**四条**（与 `progress-observability` R3 / `V3-R3-1` 一致；G2 重过 🔴N1 的承载义务，见 notes 的归属补充）。
- [ ] `### Confusions` 段固定存在，并标注"advisory 输入，不用于评分"。
- [ ] 总表说明段写明派生视图与优先级（workpad 优先）；新增列含基准哈希与退回模式。
- [ ] 简报模板含 attempt 字段与 blocked 三段式。
- [ ] "开工前先 reconcile 台账"三步与"临时改动记录并回滚"在执行文档可检索到。
- [ ] `AGENTS.md` 含规则层写入权分工；本 ticket 未编辑 `.opencode/agents/*.md`。

---

## T06 — 配置清单修复（幽灵技能与路径错误）

**What it delivers**
消灭"配置与文件系统已经矛盾"这一类失败（P2 / P3）：配置清单引用的技能全部存在，每条产物路径按**产物归属**取真值并与对照物逐条一致。

**Blocked by:** T04

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- `openspec/config.yaml` — `skills:` 段把 `need-explorer` / `spec-writer` / `contract-builder` / `plan-qc` / `build-executor` 替换为现行技能名（`research` / `to-spec` / `to-tickets` / `implement` / Phase 2 无外部技能依赖）；修正 `phases` 注释；修正产物路径段 —— 依设计说明 §补充裁决 问题 8 的**真值表**：`artifacts.spec.path` = **变更局部规约目录**（`openspec/changes/{name}/specs/`），**新增**共享规约条目 = `openspec/specs/`（Phase 5 同步目标），`artifacts.contract.path` = `openspec/changes/{name}/execution-contract.md`（**补 `.md` 扩展名**），`artifacts.qc-report.path` / `artifacts.review-report.path` = 变更局部的两份报告文件，`archive.path` = `openspec/changes/archive/`；核对 `gates:`（T04 已加）与 `contract.ticket_fields`（T03 已加）。
- 对照物：每条路径都必须能在 `WORKFLOW.md` 的产物段（T04 已补齐两份报告的路径）或契约的 implementation notes 中找到同值。
- **不做**：不编辑 `WORKFLOW.md`（其产物段补齐落在 T04，本 ticket 只读它作对照物）—— 保证与 T05 的文件集合不相交。

**Acceptance criteria**
- [ ] 配置清单解析出的技能名集合 ⊆ `.opencode/skills/` 目录集合（差集为空）。
- [ ] 五个幽灵技能名在配置清单中命中数 = 0（含阶段注释）。
- [ ] 配置清单的每条产物路径都能在执行文档产物段或契约 implementation notes 中找到**同值对照物**（不一致项 = 0，无对照物项 = 0）。
- [ ] `artifacts.spec` 指向变更局部规约目录；共享规约目录有独立条目；契约路径含 `.md` 扩展名。
- [ ] `gates:` 段每个门禁有非空被审产物集；per-ticket timeout **仅**逐 ticket 推进的阶段声明（与 `gate-quality` R3 一致，不要求每个门禁都有）。
- [ ] `contract.ticket_fields:` 段含 `attempt` 与 `Status`。
- [ ] 反例演练：临时把某技能名改回幽灵名 → 依 T04 的 preflight 规则应判定为拦截（演练后还原）。
- [ ] 本 ticket 未编辑 `WORKFLOW.md` / `AGENTS.md`（改动文件集合仅 `openspec/config.yaml`）。

---

## T07 — 专家定义集治理（人设残留清理 + 12 个边界段补齐）

**What it delivers**
让专家人设与自身职责边界不再对打（P5）：三个文件的外部技术栈残留清零，12 个文件的边界段认识门禁分级 / blocked / 返工模式义务 / 台账写入权范围。**本变更中所有编辑专家定义集的改动全部集中在本 ticket**（Phase 2 质检 B2 修复：T03 / T05 的专家定义集类 AC 已改为由本 ticket 承载，避免归属错位与其阻塞序倒置）。

**Blocked by:** T03, T04

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- **per-ticket 超时预算声明**：90 min（宽粒度切片：12 个文件 + 4 类边界句子；依 `gate-quality` R3 的 per-ticket 覆盖规则在此声明）。
- `.opencode/agents/agents-orchestrator.md` — 删除 Laravel/Livewire/FluxUI 引用与外部专家全量清单（含"编排者启动命令"示例段）；边界段补 reconcile 派发前置条件与 blocked 上报路径。
- `.opencode/agents/project-manager-senior.md` — 删除外部记忆库目录约定、外部任务清单路径、FluxUI/Laravel 集成要求、`home.blade.php` / `flux:navbar` 类模板产物、Unsplash 类图片来源约定、外部截图脚本；改为"只出 Phase 2 质检报告"的职责描述；边界段补门禁分级与 Validation Matrix 核对职责。
- `.opencode/agents/testing-reality-checker.md` — 重写"强制性流程"为与 Bug 诊断角色一致的内容（反馈环 → 复现 → 假设 → 验证）；边界段补 blocked 三段式与回归验证职责。
- 其余 9 个专家文件 — 仅边界段补**四类句子**（按角色取适用项），正文不改：
  1. 本阶段门禁分级 + 缺基准哈希即门禁不成立；
  2. blocked 三段式 brief 义务与禁止条款；
  3. 返工模式声明义务（裁判角色）/ 无权改判（接收方角色）；
  4. **台账写入权范围**（专家仅可写自身被派发 ticket 的区段；门禁记录行不可写）—— 其语义由 `progress-observability` R3 定义，本处只补句子（闭合 `progress-observability` V3-R3-3 的专家定义集侧要求）。

**Acceptance criteria**
- [ ] 三个文件的外部技术栈关键词扫描命中数 = 0（框架名 / 组件库名 / 外部记忆库目录名 / 外部截图脚本名 / 外部图片站点名）。
- [ ] 三个文件的正文与末尾「🚧 职责边界」无互相打对台的表述（逐条比对，冲突项 = 0）。
- [ ] 12 个专家文件的边界段均含适用的**四类**句子（门禁分级 / blocked 三段式 / 返工模式义务 / 台账写入权范围）。
- [ ] 至少一个文件的边界段含"仅可写自身被派发 ticket 的区段"语义（闭合 V3-R3-3 的专家定义集侧）。
- [ ] 其余 9 个文件的正文改动为空差异。
- [ ] 专家 slug 名未变（路由表与配置清单引用的名字仍然有效）。
- [ ] 本 ticket 是本次变更中**唯一**编辑 `.opencode/agents/*.md` 的 ticket；T03 / T05 的改动文件集合不含专家定义集。

---

## T08 — 运行时入口同步（派生副本，本变更的关键路径）

**What it delivers**
让本变更的新规则**真的在运行时生效**：把 preflight / reconcile / blocked / attempt / 返工模式 / 门禁分级写进主 Agent 运行时协议，并建立"副本不得独立演进"的派生标记。**在此之前，本变更是死文档。**

**Blocked by:** T04, T05, T06, T07

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- **per-ticket 超时预算声明**：90 min（宽粒度切片：8 类规则 + 派生标记 + 差异清单；依 `gate-quality` R3 的 per-ticket 覆盖规则在此声明）。
- `/Users/amireux/.zcode/skills/sdd/SKILL.md` 与 `/Users/amireux/.agents/skills/sdd/SKILL.md`（**两份必须逐字节一致**）：
  - 头部加**派生标记**：派生自规则集 `/Users/amireux/Documents/project/openspec-workflow` 的 `<revision>`（revision = 规则文档 + 执行文档 + 词汇表 的聚合内容哈希前 12 位，按设计说明 §4.2 算法），并声明"权威源为规则集，本副本不得独立演进"。
  - 头部加**差异清单**（相对于权威源的运行环境适配差异，本次唯一一条：`agents-orchestrator` 的编排职责在运行时由主会话吸收）。
  - 技能数量口径：把「19 个方法论技能」及所有落在**允许清单**之外的计数表述（清单仅含「24 个技能」「19 个上游内嵌技能」「5 个 OpenSpec 自带技能」；实测漂移形态含 `19 个内嵌技能` / `19 个流水线技能` / `19 个方法论技能`）统一为清单内表述。
  - 调度协议（第 4 节）加：派发前必须完成 preflight 与 reconcile；门禁通过后写基准哈希（仅主 Agent）；缺哈希不派发。
  - 加 blocked 出口与三段式 brief；加返工模式声明与 attempt 注入语义；加超时预算（含 per-ticket 可覆盖）与"报告并停下"语义；加"审查意见逐条表态"。
  - **清除与派生关系冲突的表述**：原文中"工作流主目录（规则集，**只读**）""**不要修改规则集目录**""规则集中如引用不存在的技能/专家，以 … **与本文件清单为准**"三处与"权威源为规则集、副本不得独立演进"直接矛盾，必须改写为"权威源为规则集，副本只做环境适配；副本内容不得反向覆盖规则集"。
  - **仓库外改动**：仅限这两个文件，且必须由用户显式授权后进行。

**运行前提与降级条件（Phase 2 质检 B6）**
- **前置动作（任何情况下都必须先做）**：Phase 3 **必须先向用户请求仓库外写权限**，并把"已请求授权 + 用户结论"记入台账（进度条目）。**未记录授权请求的，不得进入降级支** —— 否则"从未询问用户"会被洗成"未授权"，那本身就是一种带手续的静默跳过（Phase 2 质检 §5(b) 的保留意见）。
- **用户授权且副本已同步** ⇒ 本 ticket 的同步类 AC 逐条判真。
- **用户已请求但未获授权** ⇒ 本 ticket **降级为 `advisory`**（依 `gate-quality` R2：只记录不阻断，**不判不通过**），并且**必须**：
  1. 在 Phase 3 报告中显式声明「运行时副本未同步 ⇒ **本变更在运行时不生效（死文档状态）**」；
  2. 在台账的门禁记录行 / 进度条目记录该结论与"已请求授权但用户未授权"这一事实；
  3. 在 T09 与本 change 相关规约的 DoD 中把该项标注为"未授权时按降级条件处理"；
  4. 把该事实作为**遗留风险**移交 Phase 5 与下一 change。
- 禁止以"未授权"为由静默跳过（既不得伪造同步，也不得当成已完成）。

**Acceptance criteria**
- [ ] **授权请求前置（任何支都必须逐条满足）**：台账中存在"已向用户请求仓库外写权限"的进度条目，且记录用户结论（授权 / 未授权）。
- [ ] **路径判定（先判定走哪一支）**：授权且已同步时，本文「同步类 AC」逐条按"通过"判定；已请求但未授权时，本文「同步类 AC」整体降级为 advisory 并记为"不适用"（**不记"不通过"**），同时下列「降级支 AC」逐条满足。
- [ ] **同步类 AC**（授权支适用）：两份副本逐字节比对差异为空。
- [ ] **同步类 AC**：每份含派生标记（规则集绝对路径 + `<revision>`）与差异清单（含 orchestrator 职责吸收一条）。
- [ ] **同步类 AC**：运行时协议中 preflight 与 reconcile 出现在派发之前；门禁通过后写基准哈希；缺哈希不派发（可检索到）。
- [ ] **同步类 AC**：运行时协议含 blocked 三段式、返工模式声明、attempt 注入、超时预算（含 per-ticket 覆盖）、审查意见表态五类规则。
- [ ] **同步类 AC**：运行时协议的技能计数表述通过允许清单法判据（清单外片段命中数 = 0；实测漂移文本 `19 个方法论技能` 已改掉）。
- [ ] **同步类 AC**：副本正文无与"权威源为规则集、副本不得独立演进"相冲突的表述（重点核对"规则集只读 / 不要修改规则集目录 / 以本文件清单为准"三处已改写）。
- [ ] **同步类 AC**：规则集侧的"规则变更类 change 的规约集中至少一份 DoD 必须含运行时副本同步条目"**已由授权补正轮交付**（落点 = 规则层与执行文档），本 ticket **只负责核对其存在**（可检索到即可）；本 ticket 不改规则集（§0 归属 = 仅两份副本）。
- [ ] **降级支 AC（未授权时适用）**：降级四项（报告显式声明 / 台账记录结论与未授权事实 / T09 与 DoD 标注 / 遗留风险移交）逐条满足，且声明文本中含"本变更在运行时不生效（死文档状态）"字样。
- [ ] 仓库外改动严格限于这两个文件（授权支：改动仅此两文件；未授权支：改动为空差异）。

---

## T09 — 集成验收（执行 5 份规约的 Validation Matrix）

**What it delivers**
一次性承诺"运行时生效"这一 green：对 5 份规约的全部验证项执行核对，产出核对结论；并**为台账产出可直接取用的示例门禁记录行（内容 + 独立复算的 baseline-hash）并提请主 Agent 写入**，证明基准哈希链路可端到端跑通。

**Blocked by:** T08

**Status:** ready-for-agent

**attempt:** 0

**implementation notes**
- 逐份执行 5 个 capability 的 Validation Matrix（`state-machine-semantics` / `gate-quality` / `progress-observability` / `doc-config-governance` / `glossary-and-contract-precedence`）。
- 执行方式严格按各行的"验证方式"列（检索 / 计数 / 解析 / 比对 / 反例演练）；不得用"人工判断合理"替代。
- 产出核对结论（fatal 全通过 + advisory 结论记录），写入 change 目录下的验收记录（命名与位置由 Phase 3 依项目惯例确定），并把结论写进台账进度条目。
- 演练：对本 change 自身执行一次 `enter(Phase 4)` —— preflight 三项 + 对 G4 门禁的 reconcile 比对，产出示例门禁记录行的**内容与复算值**并**提请主 Agent 写入**（写入权仅主 Agent；本 ticket 不自行写门禁记录行）。
- **不改动规约集本身**：规约集的 DoD 复选框与 Validation Matrix 均为 G2 被审产物集的成员，本 ticket 只读、只在验收记录中给出判定（勾选会触发 drift）。

**Acceptance criteria**
- [ ] 5 份规约的 Validation Matrix 全行均被执行，每行给出结论（通过 / 不通过 + 证据）。
- [ ] 全部 fatal 验证项通过；advisory 验证项均有结论（不要求通过）。
- [ ] **R↔V 覆盖自查**：逐份解析矩阵 ID 中段的需求号，与 `### R<n>` 集合求差集 —— 5 份差集均为空（含 `state-machine-semantics` R2、`glossary-and-contract-precedence` R5）。
- [ ] 反例演练四项已执行并有记录：① 幽灵技能名触发 preflight 拦截；② 上游产物改动触发 drift 并级联作废；③ 台账无对应门禁记录行 → 按 drift 处理；④ 忽略审查意见导致复审不通过。
- [ ] **台账示例门禁记录行**：门禁记录行的写入者**仅主 Agent**（`AGENTS.md` 的写入权分工），本 ticket 无权写入 ⇒ 本 AC 的合规动作是**提请主 Agent 写入**，并交付可直接取用的**行内容 + 独立复算的 baseline-hash**（字段齐备：gate-id / 被审产物集 / baseline-hash / 结论 / mode / attempt / 时间戳）。**判据 = 已提请 + 行内容与复算值齐备**；"台账中已出现该行"由主 Agent 的实际写入决定，不作为本 ticket 的通过条件。
- [ ] **5 份规约的 DoD 逐条核对**：在验收记录中**逐条给出判定**（含"运行时副本已同步且派生标记 revision 已更新"条；**未获用户授权时按 T08 的降级条件处理并显式记录**）。**注**：勾选规约集内的复选框 = 改动 G2 被审产物集 ⇒ 触发 drift，故本 ticket **不改动规约集本身**，以"验收记录中的逐条判定 + 该判定可回溯"为等价交付。
- [ ] 结论回流主 Agent 汇总（不由实现专家直接面向用户）。

---

## 字段与状态约定

- **attempt**：契约初版全部为 `0`；Phase 3 首次派发注入 `1`；「微调回流」递增，「推倒重来」归 `1`（语义权威见词汇表与规约 `state-machine-semantics`）。
- **Status** 取值域：`ready-for-agent` / `in-progress` / `done` / `blocked` / `returned`。
- **blocked**：必须附三段式 brief（缺什么 / 为什么阻塞验收 / 需要人做什么具体动作）；不得用 blocked 逃避困难任务。
- **门禁与基准哈希**：Phase 2 质检通过（G2）后，由**主 Agent** 计算并对"规约集 + 契约 + 设计说明"写入基准哈希；Phase 3 每次派发前比对。缺失 ⇒ 门禁不成立。
- **本契约自身的示范义务**：全部 ticket 携带 `attempt: 0`（A4 条款要求 attempt 进入契约）；每张 ticket 的 acceptance criteria 为可机械核对的 checklist。
- **文件所有权不变式（B3 修复后）**：任何时刻只有一张未完成 ticket 在编辑同一文件；文件集合划分见 §0 的表。若实现期间发现某 ticket 需要新增文件归属，必须先更新 §0 的表与 blocking edges，不得就地并发编辑。
- **per-ticket 超时预算**：默认 30 min 为下限；宽粒度 ticket 在本契约内以"**per-ticket 超时预算声明**"行显式覆盖（T05 / T07 / T08 已声明 90 min）；未声明者按默认值。覆盖值必须有声明位置，不得隐式放宽。
- **契约字段完整性自查（Phase 2 可核对）**：每张 ticket 含 Title / What it delivers / Blocked by / Status / attempt / implementation notes / Acceptance criteria 七项；`attempt` 字段覆盖 9/9。
