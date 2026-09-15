# 流水线词汇表（Pipeline Glossary）

> **这是流水线自身的词汇表，不是目标项目的领域词汇表。** **三类**术语的落点与**判定规则**是硬切分：
>
> - **本文件** → 本次及后续变更引入的**流水线机制术语**（reconcile / blocked / workpad / 门禁分级 …）
>   - 判定规则：术语描述的是"**流水线自己怎么运转**" ⇒ 写这里。
> - **[`CONTEXT.md`](../CONTEXT.md)** → **目标项目的领域术语**，由 Phase 0 的 `product-manager` 用 `grill-with-docs` + `domain-modeling` 即时写入（该文件是给目标项目用的模板，保持纯净）
>   - 判定规则：术语描述的是"**目标项目在做什么业务**" ⇒ 写 `CONTEXT.md`。
> - **[`CONTEXT.md`](../CONTEXT.md) 的「技术词汇表」段（`codebase-design` 约定）** → **一般编程概念**（方法论词汇）
>   - 判定规则：**任何项目都用得上的方法论词** ⇒ 归**领域模板的技术词汇段**；**本词汇表不收录**一般编程概念（避免第二定义点与重复维护）。
>
> **受控澄清的例外**：对既有条目的措辞做**语义澄清**（**不新增术语、不改其他条目**）允许由引入该澄清的 change 在**同一个 change 内**进行 —— 因为本词汇表是机制术语的**唯一定义点**，冲突必须就地消解；**具体范围与记录要求**见 `doc-config-governance` R5。这是 SPEC 优先（`glossary-and-contract-precedence` R3）在文档层的第一步应用：**改的是措辞，不是语义**。
>
> 定义来源与决策依据见 `docs/adr/`（尤其 ADR-0001 ~ ADR-0004）。

## 状态机语义

**workpad**:
某个 change 的**唯一持久台账** —— 恰好一份，只编辑不新建（禁止另发总结/汇报文件）。
是"这个 change 现在处于哪个阶段、门禁结论凭什么成立"的唯一事实来源。
_Avoid_: 进度报告、状态文件、summary、另起的汇报文档

**单一权威状态（single authoritative state）**:
一个 change 的运行状态只存在于它的 workpad 中，其余文档（spec、报告、契约）都是产物而非状态载体。
_Avoid_: 文档里叙述的流程状态、口头约定

**workpad 环境戳**:
workpad 顶部的固定一行 `<host>:<abs-path>@<revision>`，标明这份台账是在哪台机器、哪个绝对路径、哪个版本上产生的。
`<revision>` 取关键文档集（路由与规则文档 + 流程执行文档 + 本词汇表）内容哈希的短前缀。**不依赖 git**：即使所在仓库有 git 历史也不取提交号。
关键文档集任一文件缺失或不可读时，回退为字面量 `nogit`。
_Avoid_: git commit message、分支名

**reconcile-before-dispatch**:
每次阶段派发**前**执行的动作：比对「本次读到的上游产物内容哈希」与「上游门禁通过时记录在 workpad 中的哈希」。
不等即判定 drift，上游门禁结论作废，必须先退回重过该门禁。
_Avoid_: 复核、二次检查（表述过泛）

**reconcile 基准哈希**:
上游门禁通过时写入 workpad 的产物内容哈希。它把"门禁结论"与"当时审的那份产物"绑死。
阶段 exit criteria 必须包含"写入基准哈希"，漏写即该门禁不成立。
_Avoid_: 版本号、时间戳

**drift（上游漂移）**:
上游产物在门禁通过之后被改动，导致门禁结论不再对应现存产物。
drift 的后果固定为：上游门禁作废 → 退回重过门禁 → 才允许重新派发。
_Avoid_: 变更、不一致、脏数据

**blocked**:
一等状态，与"失败"、"返工"并列且互斥：subagent 缺权限/密钥/关键信息时进入。
必须产出**三段式 brief**（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；
流水线停在当前阶段等待人类输入，不自动重试、不降级放行。
若能在**显式记录假设**的前提下继续推进，则禁止声明 blocked。
_Avoid_: 失败、error、卡住、需要帮助

**attempt**:
返工计数。**微调回流**时递增并续跑（prompt 明确写"从当前状态续做，不要重做已完成的调查"）；
**推倒重来**时归 1（废弃旧产物、重新 kickoff）。
进入执行契约：每张 ticket 携带 attempt 号，供 Phase 3 注入正确的 prompt 语义。
_Avoid_: 重试次数、retry count

**微调回流**:
一种返工模式：目标与范围不变，仅修正被指出的问题，保留已完成的调查与产物。
_Avoid_: 小改、迭代

**推倒重来**:
一种返工模式：方向性重做，废弃旧产物、重新走 kickoff，attempt 归 1。
_Avoid_: 重做、打回

## 门禁质量

**gate（门禁）**:
阶段之间的判定点，其结论决定流水线继续、回流还是停下。每个门禁必须声明分级与超时预算。
_Avoid_: 检查点、checkpoint、评审

**gate fatal**:
该门禁失败即**阻断**流程（如 Phase 2 方案质检、Phase 4 审查失败必须退回）。
_Avoid_: 硬性检查、必须通过

**gate advisory**:
该门禁失败**只记录不阻断**（如架构体检、`Confusions` 内容质量、术语是否已入词汇表的提醒）。
_Avoid_: 软性检查、可选项

**门禁超时预算**:
每个门禁允许的最长时长（phase timeout 与 per-ticket timeout）。
超时后正确行为是**报告并停下**（可转 blocked），而非自动重试或延长等待。
blocked 状态不计入 phase timeout。
_Avoid_: 超时重试、退避

**preflight**:
每个阶段启动**前**的机械校验：`config.yaml` 引用的技能在 `.opencode/skills/` 存在、路由到的 agent 在 `.opencode/agents/` 存在、上游产物存在且非空。
任一不过即**拦截并停在当前阶段** —— 不崩溃、不跳过、不硬着头皮上。
_Avoid_: 前置检查（表述过泛）、环境检查

**Validation Matrix**:
spec 的必需章节：每条需求 ↔ 验证方式 ↔ 由谁在哪个阶段验证的对照表。把 Phase 2 的"可测试性"从主观判断变为机械核对。
_Avoid_: 测试计划、验收表

**Definition of Done（DoD）**:
spec 的必需章节：用可机械核对的条件说明"这个 change 什么情况下算完成"，逐条可判定 true/false。
_Avoid_: 完成标准（模糊表述）、交付清单

## 可观测性与协作纪律

**Confusions 段**:
workpad 底部固定存在的段落，记录执行过程中**真实的困惑点**（含已解决与未解决的）。
它是 advisory 输入：用于回流判断与后续架构体检，不用于评分。
_Avoid_: 问题列表、FAQ、备注

**审查意见表态**:
Phase 4 的每条意见（含 inline）在 Phase 3 必须三选一 —— `accept` / `clarify` / `justified pushback`，
且**改代码之前先声明所采取的模式**。禁止静默忽略后声称已修复。
_Avoid_: 已处理、已修复、see above

**SPEC 优先**:
契约原则：实现可以是 spec 的超集，但**不得与 spec 冲突**；若语义变化，必须在同一个 change 内更新 spec。
_Avoid_: 以实现为准、以代码为准
