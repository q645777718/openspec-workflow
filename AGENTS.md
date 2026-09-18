# OpenSpec Workflow — 专家配对版多 Agent Pipeline

本项目使用**增强版 OpenSpec 工作流**：流程骨架来自 OpenSpec + Matt Pocock 工程技能，
角色由 [agency-agents-zh](https://github.com/jnMetaCode/agency-agents-zh) 精选专家担任。
专家定义在 `.opencode/agents/`（`mode: subagent`，通过 `@slug` 调用），每个文件末尾附有**职责边界硬约束**。

---

## 本文件的权威范围与判定规则（决策性内容）

三份流程文档各有**唯一切分维度**的所有权，**同一事实只有一个权威落点**，其余位置一律以**链接**引用（不复制内容）：

| 文档（资产角色名） | 权威范围 | 判定规则 |
|---------------|---------|---------|
| **规则文档**（本文件 `AGENTS.md`） | **谁做什么** —— 路由表、四条铁律、门禁分级、专家与技能清单、配置入口 | 问题答案若为"应该由谁做 / 是否阻断" ⇒ 归本文件 |
| **执行文档**（[`WORKFLOW.md`](WORKFLOW.md)） | **怎么做** —— 各阶段执行步骤与阶段进入协议、preflight / reconcile / blocked 出口、返工注入语义、门禁超时预算 | 问题答案若为"按什么步骤做 / 超时多少" ⇒ 归执行文档 |
| **引导文档**（[`README.md`](README.md)） | **怎么上手** —— 环境要求、安装、跑一次变更的最短路径、目录结构 | 问题答案若为"新用户怎么开始" ⇒ 归引导文档；只允许**链接**流程细节 |

**边界模糊处的分工**：门禁的**分级**（谁该 fatal）是决策，归本文件；门禁的**超时预算具体值**是操作，归执行文档。两份文档各自只写自己那一半，互不复制。

**七个事实的唯一权威落点**（其余位置只允许链接）：

| 事实 | 唯一权威落点 |
|------|------------|
| 阶段数 / 阶段名 / 各阶段执行细节 | 执行文档 [`WORKFLOW.md`](WORKFLOW.md) |
| 专家数 / 技能数 | 本文件「专家与技能清单」 |
| 门禁分级 | 本文件「门禁分级」段（判定规则与适用范围；门禁表字段见配置清单） |
| 门禁超时值 | 执行文档 [`WORKFLOW.md`](WORKFLOW.md)（机器可读值见配置清单） |

> 机制术语（workpad / reconcile / drift / blocked / attempt / gate 分级 / Validation Matrix / DoD …）的唯一权威定义点 = [`docs/glossary.md`](docs/glossary.md)，本文件只使用其术语，不另造同义词。

---

## Pipeline Overview

各阶段的**执行细节**（步骤、产物、出口条件）不在本文件 —— 唯一权威落点是 [`WORKFLOW.md`](WORKFLOW.md)。
本文件只定义**路由决策**（谁做什么）：

| 阶段 | 主责专家（slug） | 路由性质 |
|------|----------------|---------|
| Phase 0 对齐 | `product-manager` | 人机对话：需求访谈与术语定义 |
| Phase 1 设计 & 规约 | `engineering-software-architect` | 设计与规约（不写实现） |
| Phase 2 方案质检 | `project-manager-senior` | **review-only**：只出质检报告 |
| Phase 3 实现 | `engineering-frontend-developer` / `engineering-backend-architect` | 按契约实现（TDD） |
| Phase 4 审查 | `engineering-code-reviewer` | **review-only**：只出双轴报告 |
| Phase 5 归档 & 同步 | `engineering-technical-writer` | 归档与规约同步 |

> 上表中的阶段名为**引用**（用于表达路由决策）；**阶段数与阶段名的唯一权威落点 = 执行文档 [`WORKFLOW.md`](WORKFLOW.md)**，本文件不定义阶段细节。

跨阶段与独立角色（编排者 / Bug 诊断 / 架构体检）见下方「Cross-Cutting & Independent」。

## 四条铁律

1. **编排者不干活** — `agents-orchestrator` 只路由、只传递产物。
2. **裁判不修理工** — Phase 2 / Phase 4 只出报告；bug 一律回流 Phase 3 修复，裁判只验证回归。
3. **边界即法律** — 专家文件末尾「🚧 职责边界」与其人设冲突时，以边界为准。
4. **单一对外入口** — 用户只与主 Agent 交互。全部专家 `mode: subagent`，由主 Agent 按本文件路由表调度，产物回流主 Agent 汇总；专家不直接面向用户。

**铁律的约束力延伸：状态机语义（规则层）**

以下各条是**硬约束**（不是建议）；其操作步骤的唯一权威落点在执行文档：

- **`reconcile-before-dispatch` 有约束力**：阶段派发**前**必须完成上游门禁基准哈希的比对。**不等 ⇒ `drift`** —— 该门禁及其**全部下游门禁**结论**作废**，必须退回产出该被审产物集的阶段、重过门禁后重新派发；**台账中不存在对应的门禁记录行 ⇒ 按 `drift` 处理**（"没有基准可比对"不等于"上游可信"）。
- **`blocked` 是一等状态**：与 `pass` / `return` 并列且**互斥** —— 缺权限 / 密钥 / 关键信息时走 `blocked`（**必须**产出三段式 brief：缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作），流水线**停在当前阶段**等待人类输入，不自动重试、不跳过。
- **`blocked` 的禁止条款**：**若某阶段能在显式记录假设的前提下继续推进，则禁止声明 `blocked`** —— `blocked` 只用于"不解决就无法判定验收"的情形，不得用于逃避困难任务。
- **单一权威状态**：一个 change 的运行状态**只存在于它的 workpad 台账**；规约、契约、报告、诊断单一律不得成为"实际状态"的载体。
- **基准哈希链不可缺**：每个 `gate fatal` 门禁的**覆盖集 / 算法 / 记录位置 / 写入者 / 时机**由**执行文档单一定义**（唯一权威落点）；本文件只声明其后果 —— `pass` 之后未写入基准哈希 ⇒ **该门禁不成立**，下游必然按 `drift` 处理。

**台账写入权分工（规则层）**

| 台账位置 | 写入者 |
|---------|-------|
| **门禁记录行**（`gate-id` / 被审产物集 / `baseline-hash` / 结论 / `mode` / `attempt`） | **主 Agent 独占**；裁判专家只在报告中给出"被审产物集清单 + 结论"，**不写台账** |
| **进度条目**与 **`Confusions` 段** | 派发中的专家，**限自身被派发 ticket 的区段**（其余区段不可写） |

> 专家定义集侧的对应句子（"仅可写自身被派发 ticket 的区段"）落在 `.opencode/agents/*.md` 的「🚧 职责边界」。
> 台账的**形状**（环境戳固定一行 / `target` / `change` / 门禁记录表 / 进度条目 / `Confusions` 段）由**台账模板** [`.superpowers/sdd/progress.md`](.superpowers/sdd/progress.md) 固定；台账的**填写纪律**（单一持久 workpad：恰好一份 / 只编辑不新建 / 禁止另发总结文件；开工前先 reconcile 台账；临时性验证改动记录并回滚）的唯一权威落点 = 执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的「阶段进入协议」节。本段只声明**谁写什么**（决策），不复制形状与纪律（操作）。

---

## 门禁分级（fatal / advisory）：判定规则与适用范围

每个门禁必须声明分级，取值域只有两个。**分级判定属决策，权威落点 = 本节**；具体门禁表、被审产物集与超时预算的字段形状落在**配置清单**，**超时数值**落在**执行文档**（本文件不写超时数值）。

**判定规则（怎么判）**：

1. **gate fatal** —— 失败即**阻断**：必须退回或停下，不得放行。"它是某阶段交付的验收"或"下游门禁的成立以它为输入"时，必须判 fatal。
2. **gate advisory** —— 失败**只记录不阻断**：必须被执行并**记录结论**（记录在台账进度条目或门禁记录行），但**不判不通过**、不改写流程走向。
3. **不允许"未分级门禁"**：清单之外的门禁必须显式归入 fatal 或 advisory 之一。
4. **不允许"空被审产物集"的门禁条目**：门禁必须同时给出被审产物集（供基准哈希使用）。某阶段的验收若由其下游门禁承担，就**不得**再单设一个空产物集门禁；某阶段的时长约束若只是**阶段预算**，就**不得**写成门禁条目。

**适用范围（本流水线的分级结论）**：

| 分级 | 覆盖（gate-id） |
|------|----------------|
| **fatal —— 5 个阶段门禁** | `G0` Phase 0 出口、`G2` Phase 2 方案质检、`G3` Phase 3 出口、`G4` Phase 4 审查、`G5` Phase 5 归档 |
| **advisory —— 3 类** | `GA` 架构体检（独立流程）、`GB` 台账 `Confusions` 段的内容质量、`GC` 新术语是否已入词汇表 |

- **Phase 1 不单设门禁**：其验收由 `G2` 承担；Phase 1 只有**阶段预算**（不是门禁条目）。
- **Phase 2 质检清单**中的五项机械核对项均为 **fatal**：① `Validation Matrix` 格式合规；② `Definition of Done` 格式合规（**含**：规则变更类 change 的规约集中**至少一份** DoD 含「运行时副本已同步，且其派生标记的 `revision` 已更新」条 —— 见下方「运行时副本是派生副本（防再漂移）」节）；③ **R↔V 覆盖差集为空**；④ 规约集内不得出现文件路径与代码片段；⑤ **双向样本齐备且既有缺口已登记**（依据 `gate-quality` R7：本次**新增或被修改**的验证项须成对给出必过 `G-` / 必失败 `B-` 样本；既有验证项**不追溯**，但须显式登记并附「触发条件 = 其下次被修改」）。同清单中的「术语入表复核」为 **advisory**（必须记录结论）。
- **Phase 4 审查意见表态**：未表态的意见视为**未处理** ⇒ 复审不得判 `pass`（回流 Phase 3）。
- 门禁结论的三出口（`pass` / `return`（必须附返工模式）/ `blocked`）及其后果见上节「铁律的约束力延伸」与执行文档。

---

## 证据形态（可复跑优先）

**判据的证据必须能在仓库内复跑。** 这是**决策**（要求什么），运行方式见执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的「门禁质量」节。

- **可复跑优先** —— 凡判据**能**写成仓库内脚本的，**必须**写成脚本，并在报告/台账中给出**命令 + 实际输出**；**不得**只留一次性人工命令。
- **证据不得只落在临时目录** —— 凡"字节级未改 / 空差异 / 逐字节一致"类证据，必须由**仓库内脚本**产出。理由：临时目录在会话结束后不可复现，等于该证据不存在。
- **该条堵上的遗留** —— 归档 `review-report.md` 的 **L-12**：「跨 change 只读基线缺失：'字节级未改 / 空差异'类证据落在 `/tmp` 且已清理；`revision` 复算脚本在运行时不可用」。基线快照与复算脚本自此都是**仓库产物**。
- **与 preflight 的分工** —— preflight 做"存在性核对"，本条管"判据证据的形态"，两者都不做语义判断。

> ⚠️ 本节的纪律**不改变任何门禁的分级或产物集**，也不新增门禁；它只约束**证据以什么形态存在**。

---

## 审查范围的排他声明（Phase 4 必填）

**为什么**：门禁结论的值域只有 `pass` / `return-to-phase-3`。而 Phase 4 的实际覆盖范围是**有限的** —— 它审「编码规范与坏味道」（Standards 轴）与「规约符合度、遗漏功能、scope creep」（Spec 轴），**不覆盖**正确性缺陷、安全漏洞、性能退化。报告若不声明这一点，下游会把 `pass` 误读为"代码没问题"。

**要求**（操作步骤见执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的 Phase 4）：

- 双轴报告**每轴必须含一段「本轴未覆盖」**，逐条列出**不由本轴判定**的问题类别，并指明其应走的通道（另一轴 / 普通审查 / 独立测试 / 架构体检）。
- **结论段必须显式声明**：本结论**只对该覆盖范围成立**；**不得**把 `pass` 表述为"代码没问题"。
- **单轴执行时必须声明**：若某轴本次未实际执行，报告必须写明"本次仅覆盖 X 维度，Y 维度未审"，使下游**不得**据该结论推断未审维度。
- **类别须按该轴的实际职责列举，不得照抄模板** —— 照抄会退化为无信息量的套话（本条为纪律，不设机械判据）。

---

## 刻意简化的可收割标记（Phase 3 纪律）

**为什么**：实现中"刻意的临时简化"（全局锁、平方级扫描、朴素启发式）若不留痕，会**静默腐烂** —— "以后再说"变成"永远不做"，而没人知道它在哪里、什么信号出现时该升级。

**要求**（操作步骤见执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的 Phase 3）：

- 刻意的简化**必须**在同一行注释里**成对**留下两个键：
  - `ceiling:` —— **上限**：这个简化在哪里失效；
  - `upgrade:` —— **升级触发条件**：什么信号出现时应当升级。
- **只有 `ceiling:` 而没有 `upgrade:` 的行视为腐烂**，收割时必须单独标出，**不得**与合规行混同（没有触发条件的标记是"没有升级路径的债"）。
- **收割方式**：检索全仓含 `ceiling:` 的行（跳过依赖目录与构建产物），把"**合规行数 / 缺 `upgrade` 行数**"记入报告或台账。
- **作用域**：本纪律作用于**目标项目**（本流水线构建出的产物），**不影响本规则集自身**（本规则集不含被简化的实现代码）。

---

## 运行时副本是派生副本（防再漂移）

**规则集**（规则文档 + 执行文档 + 词汇表 + 配置清单）= **权威源**；**运行时协议** = 规则集的**派生副本 / 编译产物**，**不得独立演进**。同步方向**单向**（规则集 → 副本）：副本上的实质改动**必须先落到规则集**，否则视为无效改动。副本头部固定一行**派生标记**（规则集绝对路径 + `<revision>`），使"副本是否落后于规则集"成为**一次字符串比较**；两份副本还必须**逐字节一致**。

**规则变更类 change**（改动了**规则层规则** —— 规则文档 / 执行文档 / 词汇表 / 配置清单 —— 的 change）必须满足以下三条纪律。**判定属决策，落在本节**；其**操作步骤**（写入位置、核对清单项、顺序的核对方式）的唯一权威落点 = 执行文档 [`WORKFLOW.md`](WORKFLOW.md)。

1. **DoD 必填条目** —— 该 change 的**规约集**中**至少一份**规约（承载该改动的 capability）的 `Definition of Done` **必须**含「**运行时副本已同步，且其派生标记的 `revision` 已更新**」条；其余 capability 以**引用**方式覆盖该条，**不逐份复制**。
2. **Phase 2 质检作 `fatal` 机械核对** —— 该条由 Phase 2 质检作为 **`fatal`** 核对项（并入上方「门禁分级」适用范围的第 ② 项「`Definition of Done` 格式合规」）：**规约集中命中 0 份 ⇒ 不得判 `pass`**，必须退回 Phase 1 补齐。
3. **同步晚于规则集的末次写入** —— 副本同步**必须**发生在规则集的**末次写入之后**：副本是**编译产物**，**规则集先冻结、副本后同步**。顺序颠倒（或"曾经同步过一次"）⇒ 派生标记的 `<revision>` 落后于规则集**当前** `<revision>` ⇒ 防再漂移的"一次字符串比较"退化为**假阴性**（比较看似相等、实际已漂移）。因此该条的完成判据是「**副本派生标记的 `<revision>` = 规则集当前 `<revision>`（按同一套算法复算）**」，而不是"同步动作发生过"。

**越界与降级**：副本位于**用户作用域**（仓库之外），该项改动必须由用户**显式授权**，范围严格限于这两份副本文件。**未获授权**时该条按**降级条件**处理（降为 `advisory`：只记录不阻断、**不判不通过** —— 未授权不是缺陷），但**必须**在阶段报告与台账**显式声明**「运行时副本未同步 ⇒ **本变更在运行时不生效（死文档状态）**」，并作为**遗留风险**移交归档阶段与下一 change；**禁止**以"未授权"为由静默跳过（既不伪造同步，也不当成已完成）。

---

## SPEC 优先（规约优先于实现）与裁决优先级

**SPEC 优先四条**（冲突判定与回写义务）—— 权威落点 = 本文件：

1. **超集允许** —— 实现**可以**是规约的**超集**（多做不冲突的事允许）；
2. **冲突禁止** —— 实现**不得与规约冲突**。冲突判定：实现行为与规约某条 Requirement 存在可观察的矛盾 ⇒ 以**规约集**为准，实现必须修正；
3. **同 change 回写** —— 若判定为"规约写错了"，或实现引入了规约未写且更优的语义，必须**在同一个 change 内**先把语义**回写**进规约集，再据此调整实现；禁止"以代码为准"，禁止"以后再补规约"；
4. **回写触发上游门禁作废** —— 回写规约集即改动被审产物集 ⇒ 触发 `reconcile` 的 **drift** 规则：该门禁及其全部下游门禁结论**作废**，必须重过该门禁（并写入新基准哈希）后才允许向下游派发。这是"改规约必须付代价"的机制化体现，不是例外。

**裁决优先级三条**（冲突时的权威顺序）：

1. **规约集 > 实现**；
2. **词汇表 / 决策记录集 > 单份规约的用词**（术语一律以词汇表为准）；
3. **提案 = 范围权威** —— 规约不得扩大或偷减提案已确认的范围。

---

## 访谈口径与提问质量（Phase 0）

### 访谈口径：一次一问（**本流水线的有意 opt-out**，不是漂移）

- 本流水线在 Phase 0 采用**一次一问**：每轮只问一个决策，等用户答复后再问下一个。
- 这是对 `grilling` 技能默认模式（**一轮问完整条 frontier**、编号成批给出）的**有意偏离**。技能正文自身即含两种表述（"在一轮里问完整条 frontier" 与 "_decisions_ 属于用户——逐个交给他，并等待"）；上游文档亦明确记录该偏离的**声明方式**：在使用方的指令文件中写一行 `When grilling, ask one question at a time.`
- **本节即该声明的落地位置**（规则层）；执行步骤见执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的 Phase 0。
- **理由**：本流水线的 Phase 0 是**人机同步对话**（用户逐个决策拍板），单问粒度便于逐步深挖与逐条留痕；整轮批量在认知负荷高时更易诱发下条的「假共识」。

### 四条提问质量纪律

1. **假共识防护（passivity）** —— 访谈的失败模式是：用户对几十个问题一路点头，最后拿到一份 agent 写的、自己只是没反对的方案；它**因为过程长而显得有产出**，实际没有任何决策被真正作出。
   本流水线要求：每个决策必须区分**用户明确选择**（给出选择与理由）与**用户接受推荐**（默认采纳 agent 的推荐答案）；后者必须在 workpad 中显式标注。**若一轮内全部决策均为「接受推荐」**，Phase 0 退出前**必须**提示用户确认这是其判断而非默认，并把提示与答复记入 workpad。
2. **ungrillable 判定** —— 答案取决于实际观感 / 性能 / 交互体验、靠谈话无法收敛的决策（例："这个交互应该是什么感觉"）**不是访谈问题**。命中时**停止纠缠**：转 `prototype` 产出一次性原型来回答，或走 `blocked` 索取实物证据；**不得**在 Phase 0 反复改写问法硬聊 —— 那是会话膨胀与范围失控的主要来源。
3. **agent 不得自问自答** —— 若 agent 自己回答了自己提出的问题，那是 **bug**，不是对"事实自查"的扩大解释。立即停下，改问用户。事实（可从环境查到）仍由 agent 自查；**决策一律交用户**。
4. **不设问题数量上限** —— 并必须区分两种失败模式：问题多 = 方案本身**欠定义**（**工作正常，继续问**）；问题冗余低价值 = **提问质量**问题（不是数量问题，修复点在提问方式而非计数器）。**不得**以"问题太多"为由收工；会话确实过长时，正确处置是**拆分范围或转 `prototype`**（见执行文档 Phase 0 的自检清单），而不是设一个数字上限。

> **来源与许可**：本节四条纪律取材自上游 [`mattpocock/skills`](https://github.com/mattpocock/skills)（MIT License, Copyright (c) Matt Pocock）的 `docs/productivity/grill-me.md` 与 `.out-of-scope/question-limits.md`，按本项目的术语与结构重写；**未复制上游技能正文**（技能库仍为上游快照，口径见「专家与技能清单」节）。

---

## 阶段执行细节（不在本文件）

各阶段的**执行步骤、阶段进入协议（preflight → reconcile → 派发）、产物落点、出口条件（含写入基准哈希）**属"怎么做"，
唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md)。本文件只保留**决策**：上一节的阶段路由表、上一节的七个事实落点表、下方四条铁律与 Routing Rules。

专家自身"只做什么 / 不做什么"的硬约束的唯一权威落点 = `.opencode/agents/*.md` 末尾的「🚧 职责边界」（本文件不复制）。

---

## Cross-Cutting & Independent

### Orchestrator（全流程）

**Agent:** `agents-orchestrator` — 只做路由与阶段推进、产物传递。禁止设计/写码/下审查结论。

### Bug 诊断（按需，不绑定阶段）

**Agent:** `testing-reality-checker` — 只诊断（复现、最小化、3-5 个可证伪假设、验证），修复回流 Phase 3，本角色负责回归验证。

### Architecture Health Check（定期）

**Skill:** `improve-codebase-architecture` — 扫描热点、生成 HTML 报告；用户选定候选后进入 Phase 0 由 `product-manager` 细化。

---

## Routing Rules

> **路由的前提**：任何派发前必须先完成 `preflight`（技能 / 专家 / 上游产物三项校验）与 `reconcile`（基准哈希比对）—— 见执行文档「阶段进入协议」与「门禁质量」两节。**preflight 任一不过 ⇒ 拦截并停在当前阶段**（报告并停下，可转 `blocked`），不得派发。

| Situation | Route to |
|-----------|----------|
| New idea / change request | Phase 0 → `product-manager` |
| Aligned requirements | Phase 1 → `engineering-software-architect` |
| Spec + contract ready | Phase 2 → `project-manager-senior` |
| QC approved | Phase 3 → `engineering-frontend-developer` / `engineering-backend-architect` |
| Code committed | Phase 4 → `engineering-code-reviewer` |
| Review passed | Phase 5 → `engineering-technical-writer` |
| Bug during dev | `testing-reality-checker`（诊断）→ Phase 3（修复） |
| Architecture debt | `improve-codebase-architecture` → Phase 0 |
| Spec out of sync | `opsx-sync` directly |
| Phase routing / handoff | `agents-orchestrator`（只路由） |
| **preflight 不过**（技能 / 专家 / 上游产物任一缺失或为空） | **拦截并停在当前阶段**：报告并停下（可转 `blocked`），**不派发**、不自动修正 |

### 返工模式（`return` 的两种模式）与判定权

返工只有两种模式，且**每个 `return` 结论必须声明属于哪一种**：

| 模式 | 语义 | `attempt` |
|------|------|-----------|
| `微调回流` | 目标与范围不变；保留已完成的调查与可用产物（prompt 明写"从当前状态续做，不要重做已完成的调查"） | 递增（n → n+1） |
| `推倒重来` | 方向性重做；废弃旧产物、重新 kickoff；已完成的调查不复用 | 归 1 |

**判定权四级**（权威落点 = 本节）：

1. **裁判声明（必填）** —— 出报告的 `gate fatal` 门禁裁判专家（Phase 2 / Phase 4）**必须**在报告中**声明**模式；该字段**缺失 ⇒ 报告不成立**；
2. **主 Agent 最终判定** —— **主 Agent** 可确认或**改判**；改判必须写入台账 `mode` 字段并给出理由；
3. **接收方无权** —— 目标阶段专家**无权自行改判**，只能记录异议；异议源于信息缺失且阻塞验收时走 `blocked`；
4. **用户可推翻** —— **用户可推翻**任何模式判定；推翻后由主 Agent 记录覆盖事实与理由。用户未表态时按"裁判声明 + 主 Agent 确认"执行。

> 两种模式导致的失效范围不同：`微调回流` 使被指门禁作废并级联其下游；`推倒重来` 使全部门禁作废并级联重过。两者都必须在重过门禁后写入**新的**基准哈希。

---

## 专家与技能清单（**本流水线的唯一权威落点**）

> **数量口径与成员清单只在本节定义**。`WORKFLOW.md`、`README.md`、运行时协议等其余位置一律以**链接**引用本节，**不得复述数量**（避免"三份文档各自拥有一点点真相"的漂移）。

### 专家清单（12 个）

专家定义在 `.opencode/agents/`（来自 agency-agents-zh 精选），全部 `mode: subagent`：

| Slug | 人设 | 流水线角色 |
|------|------|-----------|
| `agents-orchestrator` | 智能体编排者 | 全流程路由（不干活） |
| `product-manager` | 产品经理 | Phase 0 对齐 |
| `engineering-software-architect` | 软件架构师 | Phase 1 设计 & 规约 |
| `project-manager-senior` | 高级项目经理 | Phase 2 方案质检（只审） |
| `engineering-frontend-developer` | 前端开发者 | Phase 3 实现（前端） |
| `engineering-backend-architect` | 后端架构师 | Phase 3 实现（后端） |
| `engineering-git-workflow-master` | Git 工作流大师 | Phase 3 支援（按需） |
| `engineering-code-reviewer` | 代码审查员 | Phase 4 审查（只审） |
| `testing-api-tester` | API 测试员 | Phase 4 证据支援（按需） |
| `testing-performance-benchmarker` | 性能基准师 | Phase 4 证据支援（按需） |
| `testing-reality-checker` | 现实检验者 | Bug 诊断（只诊断） |
| `engineering-technical-writer` | 技术文档工程师 | Phase 5 归档 & 同步 |

> ⚠️ 只安装本清单列出的专家。**不要全量安装上游专家库** —— 会稀释 Agent 匹配命中率。

### 技能清单（24 个技能 = 19 个上游内嵌技能 + 5 个 OpenSpec 自带技能）

**口径**：技能 = `.opencode/skills/` 下的**技能目录**；`.opencode/skills/UPSTREAM.md`（技能库同步记录）是清单文件，**不是技能，不计入数量**。
技能库正文保持上游快照原样，本流水线**不改写技能正文**（新字段只定义在规则层）。

**19 个上游内嵌技能**（Matt Pocock 方法论，中文版，快照 `9fb0161`，内嵌清单见 [`.opencode/skills/UPSTREAM.md`](.opencode/skills/UPSTREAM.md)）：

| 技能 | 类型 | 使用方 |
|-------|------|---------|
| `grill-with-docs` | User-invoked | `product-manager`（Phase 0） |
| `domain-modeling` | Model-invoked | `product-manager`（Phase 0） |
| `research` | Model-invoked | `engineering-software-architect`（Phase 1） |
| `codebase-design` | Model-invoked | `engineering-software-architect`（Phase 1） |
| `to-spec` | User-invoked | `engineering-software-architect`（Phase 1） |
| `to-tickets` | User-invoked | `engineering-software-architect`（Phase 1→3 契约） |
| `tdd` | Model-invoked | 实现专家（Phase 3） |
| `implement` | User-invoked | 实现专家（Phase 3） |
| `code-review` | User-invoked | `engineering-code-reviewer`（Phase 4） |
| `diagnosing-bugs` | Model-invoked | `testing-reality-checker`（Bug 诊断） |
| `improve-codebase-architecture` | User-invoked | 架构体检（独立流程） |

**跨阶段稳定性护栏**（19 个上游内嵌技能的子集，按挂载点列出）：

| 技能 | 挂载点 |
|-------|--------|
| `resolving-merge-conflicts` | Phase 3 按需 |
| `setup-pre-commit` | 项目初始化（一次） |
| `handoff` | 跨会话交接 |
| `wayfinder` | 大变更预处理 |
| `prototype` | 按需（wayfinder 配套） |
| `writing-for-agents` | Phase 0/1/5 文档规范 |
| `grilling` | Phase 0 依赖（访谈原语） |
| `setup-matt-pocock-skills` | 初始化 tracker / labels |

> 专家回答「我是谁」，skill 回答「我怎么干活」—— 两层互补，不冲突。
> ⚠️ 技能已内嵌，勿再运行 `npx skills add`（双装会导致技能重复）。

**5 个 OpenSpec 自带技能**：`openspec-explore` / `openspec-propose` / `openspec-apply-change` / `openspec-archive-change` / `openspec-sync-specs`（命令入口见下方命令表）。

### OpenSpec Commands

| Command | Purpose |
|---------|---------|
| `opsx-explore` | Explore existing specs |
| `opsx-propose` | Propose spec change |
| `opsx-apply` | Apply approved change |
| `opsx-archive` | Archive completed/rejected change |
| `opsx-sync` | Sync specs with remote |

---

## Configuration

### 词汇表（机制术语的唯一定义点）

**入口**：[`docs/glossary.md`](docs/glossary.md) —— 流水线**机制术语**（workpad / reconcile / drift / blocked / attempt / gate 分级 / preflight / Validation Matrix / Definition of Done / SPEC 优先 …）的**唯一权威定义点**。

规则：

- 机制术语一律**查词汇表**；本文件、执行文档、专家定义集与报告类产物（质检报告 / 审查报告 / 诊断单 / blocked brief）只使用词汇表中的**同一术语**，不造同义词、不设第二定义点；
- "机制术语 / 领域术语 / 一般编程概念"的切分规则见词汇表顶部与 [ADR-0004](docs/adr/0004-pipeline-glossary-separate-from-context.md)；
- 目标项目**领域术语**的唯一权威落点 = [`CONTEXT.md`](CONTEXT.md)（保持纯模板，**不得写入机制术语**）。

### Issue tracker

GitHub Issues. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context. `CONTEXT.md` at root. See `docs/agents/domain.md`.

### Setup

Run `/setup-matt-pocock-skills` to reconfigure tracker or labels.

### 单一对外入口（交付模型）

```
用户 ⇄ 主 Agent（唯一对外接口）
         │  按 Routing Rules 调度；各阶段执行细节见 WORKFLOW.md（唯一权威）
         ├── @agents-orchestrator（路由顾问）
         ├── @product-manager … @engineering-technical-writer（subagent 专家，清单见「专家与技能清单」）
         └── .opencode/skills/*（24 个技能：19 上游内嵌 + 5 OpenSpec 自带）
         │
         └── 所有产物回流主 Agent，由主 Agent 统一汇总交付
```

用户永远不需要切换 Agent 或直接与专家对话；`@slug` 直呼仅用于调试目的。
