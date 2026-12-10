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
| Phase 0 对齐 | `product-manager` | 人机对话：**意图预检**、需求访谈、**需求拆解**与术语定义 |
| Phase 1 设计 & 规约 | `engineering-software-architect` | 设计与规约（不写实现） |
| Phase 2 方案质检 | `project-manager-senior` | **review-only**：只出质检报告 |
| Phase 3 实现 | `engineering-frontend-developer` / `engineering-backend-architect`（提交主责）+ `testing-integration`（L2/L3）+ 条件 `integration-diagnosis` / `release-verification` | 按契约实现（TDD）与测试一体化 |
| Phase 4 审查 | `engineering-code-reviewer` | **review-only**：只出三轴报告（Standards / Spec / Architecture & Risk） |
| Phase 5 归档 & 同步 | `engineering-technical-writer` | 归档与规约同步 |

> 上表中的阶段名为**引用**（用于表达路由决策）；**阶段数与阶段名的唯一权威落点 = 执行文档 [`WORKFLOW.md`](WORKFLOW.md)**，本文件不定义阶段细节。

跨阶段与独立角色（编排者 / Bug 诊断 / 架构体检）见下方「Cross-Cutting & Independent」。

## 阶段上下文清单

每个阶段派发前，主 Agent 必须按 `templates/context-manifest.yaml` 解析本阶段的**必读 / 禁读 / 可写 / 上游产物 / 预算**，并写入 task brief。

- **禁读是硬约束**：实现者的中间推理不得进入评审上下文；其他审查轴的草稿不得互相污染。
- **评审独立**：Phase 2 / Phase 4 **默认**新 context / 新 subagent（`isolation=new-context`）；无法隔离时报告必须声明 `isolation=degraded`（未独立/已降级）。QC 报告形状以 `templates/qc-report.md` 为准（含语义对抗三节填空纪律）。
- **无记忆子代理审核（无法开新会话时）**：审核者确认无法自行开全新会话时，主 Agent 必须发起 L3 `independent_review_delegation` 决策并等待用户弹窗批准；批准后只能启动**无记忆子代理**，其输入严格限于主 Agent 的 task brief + 共享文档清单（含文件 sha256），不得继承当前会话上下文/历史。报告必须写 `review_mode=delegated-no-memory-subagent`、`delegation_decision=<id>`、`context_inheritance=none`、`shared_inputs`；缺少任一字段 ⇒ 报告不成立。该模式不得表述为“全新独立会话”。
- **生成器 ≠ 批评者**：QC / Review 优先独立 subagent；有条件时可换模型，不作硬门禁。
- **spike 隔离**：W0 / 可行性探针使用独立 worktree；spike 代码可丢弃或带证据晋升。
- 本清单是输入声明，不是第二状态源；状态仍只在 workpad。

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
- **派发是串行的**：阶段内**按 blocking edges 顺序逐张串行推进**；**并行派发在本流水线不被承认** —— 任何产物（含契约）**不得**声明某张 ticket"可并行"。"落点文件集不相交"只用于**排布 blocking edges 以降低耦合**，**不构成**并发派发的授权。引入并发属**状态机语义变更**，须由单独的 change + 决策记录承接。
- **门禁不存在旁路**：阶段派发**必须且只能**经由阶段进入协议；**不承认**任何由产物自发声明的"偏离元数据字段"（例如自述"不启动门禁"的执行路径标记）作为合法的流程切换依据。规则变更类 change（改动规则层规则的 change）**一律**走完整流水线，含 Phase 2 质检与 DoD 的运行时副本同步条。若未来确需合法的轻量路径，**必须**以 change 形式定义它（适用范围 / 判定条件 / 记录要求），不得由产物自行声明。
- **"报告不成立"的唯一后续动作**：报告类产物的形状核对不通过（缺必填字段 / 结论取值越域 / 给出 `return` 却缺返工模式 / 被审产物集为空）⇒ 该门禁**不得判 `pass`**，其后续动作**唯一**为「按 `return` 等价处置：退回产出该被审产物集的阶段，并计入 `attempt`」。**禁止**以"重派"处置（重派不计 `attempt`，会为无限重派留口），**禁止**转 `blocked`（补齐字段即可继续推进，不满足"不解决就无法判定验收"）。
- **归属完整性**：同一产物类 / 同一动作**只能有一个主**。两处文本对同一产物给出不同归属 ⇒ 违反"同事实唯一权威落点"，必须消解为单主（适用显式归属句式：**点明归属 + 理由 + 义务承担方**）。凡规则**强制**要求"指明应走的通道"的场合，通道枚举**只能**含已定义的角色或流程；**禁止**指向未定义通道 —— 指向不存在的通道等同掩盖缺口。某类问题若**无任何归属角色**，**必须**在规约集内显式登记为**已知空白**（含「问题类别枚举」与「触发条件」），并作为**遗留风险**移交归档阶段；**禁止**静默省略。

**台账写入权分工（规则层）**

| 台账位置 | 写入者 |
|---------|-------|
| **门禁记录行**（`gate-id` / 被审产物集 / `baseline-hash` / 结论 / `mode` / `attempt` / `verified`） | **主 Agent 独占**；裁判专家只在报告中给出"被审产物集清单 + 结论 + `verified` 判定"，**不写台账**（`verified` 由**裁判判定**、由**主 Agent 写入**；**执行者不可写**） |
| **进度条目**与 **`Confusions` 段** | 派发中的专家，**限自身被派发 ticket 的区段**（其余区段不可写） |

> 专家定义集侧的对应句子（"仅可写自身被派发 ticket 的区段"）落在 `.opencode/agents/*.md` 的「🚧 职责边界」。
> 台账的**形状**（环境戳固定一行 / `target` / `change` / 门禁记录表 / 进度条目 / `Confusions` 段）由**台账模板** [`.superpowers/sdd/progress.md`](.superpowers/sdd/progress.md) 固定；台账的**填写纪律**（单一持久 workpad：恰好一份 / 只编辑不新建 / 禁止另发总结文件；开工前先 reconcile 台账；临时性验证改动记录并回滚）的唯一权威落点 = 执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的「阶段进入协议」节。本段只声明**谁写什么**（决策），不复制形状与纪律（操作）。

---

## 审批通道与身份（首次启动 bootstrap · 决策）

- **首次进入 `/sdd` 必须先 bootstrap**：每个项目一次；宿主变化或 `.flow/approval-profile.json` 失效时重跑。未 `READY` 不得宣称审批通道可用。
- **`host-popup`（仅已验证支持结构化提问的宿主，如 ZCode）**：Agent **必须**调用宿主提问工具，让人类确认审批通道与 reviewer，并完成一次弹窗 smoke；未完成 smoke 不得写 `READY`。
- **`fallback`（Cursor / Claude Code / Codex / 未知）**：**不得**声称已弹窗；走 `gate-request` + chat/CLI，reviewer 必须非 runner。
- **`blocked`（CI / 无人类）**：停在 `BLOCKED`，不得自动批准。
- **身份**：`identity_verified` 只有在 `hmac` / `command` / `oidc` / `github` 验证通过时为 `true`；默认 `none` 一律 `false`。要求强身份时，`final` 不得通过。
- **禁止**：Agent 代填 reviewer、自批、或把 `PENDING` 当 `READY`。
- 操作步骤唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md)「首次启动 bootstrap」；profile 形状见 [`templates/approval-profile.json`](templates/approval-profile.json)。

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
| **advisory —— 13 类** | `GA` 架构体检（独立流程）、`GB` 台账 `Confusions` 段的内容质量、`GC` 新术语是否已入词汇表、`intake` 需求画像/REQ 条目与类型驱动必答维度（`verify.py intake`；默认 ADVISORY，`--strict` 升 FAIL）、`trace` REQ→设计/任务/AS/测试/证据追溯（`verify.py trace`；默认 ADVISORY，`--strict` 升 FAIL）、`architecture-fitness` 高优 QAS fitness / Seam 影响面 / ADR 一致性（`verify.py architecture-fitness`；默认 ADVISORY，`--strict` 升 FAIL）、`test-evidence` 测试执行证据 / coverage passing↔test-results（`verify.py test-evidence`；默认 ADVISORY，`--strict` 升 FAIL）、`quality-metrics` 代码质量度量行（`verify.py quality-metrics`；默认 ADVISORY，`--strict` 升 FAIL）、`ambiguity-scan` 歧义扫描/示例映射/问题召回双统计（`verify.py ambiguity-scan`；默认 ADVISORY，`--strict` 升 FAIL）、`implement-trace` 实现票三动作（改前读路径 / 改中真实入口 / 改后可用可读；`verify.py implement-trace`；默认 ADVISORY，`--strict` 升 FAIL）、`selection-order` 选型顺序四步闸（约束→本地→外查→实验；`verify.py selection-order`；默认 ADVISORY，`--strict` 升 FAIL）、`fault-derivation` 结构性风险故障推导 / 反向验证（`verify.py fault-derivation`；默认 ADVISORY，`--strict` 升 FAIL）、`acceptance-closure` 验收闭包接线（引擎 / 正式验收入口 / opt-in 完成入口；`verify.py acceptance-closure`；默认 ADVISORY，`--strict` 升 FAIL；运行时逐项核证不新增 gate-id） |

- **Phase 1 不单设门禁**：其验收由 `G2` 承担；Phase 1 只有**阶段预算**（不是门禁条目）。
- **Phase 2 质检清单**中的既有七项机械核对项均为 **fatal**：① `Validation Matrix` 格式合规；② `Definition of Done` 格式合规（**含**：规则变更类 change 的规约集中**至少一份** DoD 含「运行时副本已同步，且其派生标记的 `revision` 已更新」条 —— 见下方「运行时副本是派生副本（防再漂移）」节）；③ **R↔V 覆盖差集为空**；④ 规约集内不得出现文件路径与代码片段；⑤ **双向样本齐备且既有缺口已登记**（依据 `gate-quality` R7：本次**新增或被修改**的验证项须成对给出必过 `G-` / 必失败 `B-` 样本；既有验证项**不追溯**，但须显式登记并附「触发条件 = 其下次被修改」）。⑥ **边界类覆盖差集为空**（依据 `test-quality` R2）；⑦ **可证伪证据存在**（依据 `test-quality` R3）。**完备度增列 fatal**（依据 `acceptance-coverage-completeness` / `gate-quality` R5 增列）：⑧ **等价类清单与样本映射完备**；⑨ **验收对抗攻击清单存在且角色分离**；⑩ **对抗项均已分级且关闭合法**；⑪ **漏测探针活库勾选纪律**。**人读层增列 fatal**（依据 `human-readable-layer`）：⑫ **人读摘要形状**（活动 change 含 `human-brief.md` 且必填节非空；模板扫读节存在；`verify.py human-brief`）。**构成深度增列 fatal**（依据 `implementation-depth` / `gate-quality` R10）：⑬ **构成深度表存在或合法整表 N/A**；⑭ **构成深度种子层与取值纪律**；⑮ **构成深度 deep 映射完备**。**业务落地主路径增列 fatal**（依据 `business-landing-depth` / `gate-quality` R11；与构成深度表**正交**，**禁止**用构成深度表冒充本主路径）：⑯ **业务落地映射表存在或合法主路径 N/A**；⑰ **业务结果与验收映射完备**；⑱ **选型候选两方案或合法 N/A**（条件架构探深见执行文档）。同清单中的「术语入表复核」「样本密度对照」「对抗严重度分级质量」「人读文笔复核」为 **advisory**（必须记录结论；**不**把文笔好坏设为 fatal）。
- **Phase 3 出口**的 `fatal` 项由 **3** 项扩为 **5** 项（新增「边界类覆盖差集为空」与「可证伪证据存在」；依据 `test-quality` R2/R3）；并再增列 **构成深度 deep 证据形状**（依据 `implementation-depth` R4/R6；`verify.py constituent-depth`）；再增列第 **6** 项 **故障推导表存在（信号触发或高风险时）且反向验证 ≥1 行结论为「抓住」**（或合法整表 N/A+理由；依据 `topology-fault-derivation`；机械核 = `verify.py fault-derivation`，形状核对 fatal，子命令本身仍为 advisory）。
- **业务落地主路径（与构成深度正交）**：缺「业务结果↔机制↔验收」映射或未做选型/条件架构探深 ⇒ **不得**进实现；机械核 = `verify.py business-landing`。操作步骤权威落点 = [`WORKFLOW.md`](WORKFLOW.md)。
- **工具取证卫生（跨阶段硬约束）**：准备开 Shell / 跑约定脚本前必须遵守；经 core 规则包常驻注入；**不**新增 gate-id。决策见本节上方「工具取证卫生（硬约束）」；操作见 [`WORKFLOW.md`](WORKFLOW.md)「工具取证卫生（Shell / 脚本触发前）」。
- **Phase 3 会话规程（SDD 执行 harness）**：WIP=1、开场基线、**自愈门禁环**、Pass-state gating、Maker ≠ Checker、**角色锁（改 spec 先作废 G2）**、双输入 AS refs、干净交接（含 resume）、三层终止 DoD、闭环门闩、G3 台账可复算；操作细则见 [`WORKFLOW.md`](WORKFLOW.md) Phase 3「会话规程」节（来源 `harness-delivery-hardening` + `sdd-spec-acceleration`）。
- **Phase 3 业务闭环检测（跨 seam · G3 fatal 形状）**：`testing-integration` 主责加载 `business-closed-loop-check`，对 IX/AS 声明 hop 用 CodeGraph 逐跳取证，产出 WIRED/BROKEN/N/A 表；主路径未处理 `BROKEN` ⇒ **不得**过闭环门闩 / G3。实现者可草拟 hop，**不得**自判 WIRED 充 `verified`。机械形状由 `verify.py closed-loop` 核对；操作步骤唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 3。
- **TDD 循环可读性（有意覆盖上游 `tdd`）**：本流水线 Phase 3 **必须**走完整 Red→Green→**Refactor**。上游内嵌 `tdd` 技能正文中「Refactoring is not part of the loop」类表述被**本条有意覆盖**（**不改**该技能文件任何字节；`verify.py skills` 基线仍须绿）。每个已完成实现 ticket 须在台账「Refactor 收口」节留 `done(<自述>)` 或 `N/A(<理由>)` —— **G3 fatal 形状**；机械核 = `verify.py refactor-log`。构造参数 ≥8 / 测试 arrange ≥3 同域裸构造 → **advisory** 记录（不单独挡 G3）。实现开场**必须**加载本仓自建 companion `tdd-readability`（非 pinned）；操作步骤唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 3。
- **实现票三动作齐备（advisory）**：每张实现票须齐备「改前读路径 / 改中走真实入口 / 改后验可用验可读」；机械核 = `verify.py implement-trace`；**真实性属语义审查**（不单独挡 G3）。**禁止**改上游 `implement` 技能。操作步骤唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 3。
- **固定斜杠技能（gstack 式）**：从本仓库拉到 Agent 工具时，**必须**经 [`scripts/install-agent-runtime.sh`](scripts/install-agent-runtime.sh) 挂载 `/sdd`、`/workflow-conductor`、`/cross-capability-probe`、`/business-closed-loop-check`（清单 = [`runtime-skills/PINNED.md`](runtime-skills/PINNED.md) / `invariants.json` `pinned_slash_skills`）；禁止只拷规则集而漏挂。机械核对 = `verify.py pinned-skills`。**不**把 `tdd-readability` 列入 pinned。
- **Phase 0 需求对抗 / HITL 载荷 / Scratch→Promote**：见 [`WORKFLOW.md`](WORKFLOW.md) Phase 0；`ACCEPT_WITH_RISKS` 须写入 workpad 已知风险；禁止超次静默放行。
- **Phase 0 跨能力业务交互（fatal 形状）**：`product-manager` 主责；需求拆解 **必须**含「跨能力业务交互」表（WHEN→THEN）**或**合法「无跨能力联动」声明（含理由）；多能力却两者皆无 ⇒ **不得**宣称 G0 对齐结束、不得进 Phase 1。操作步骤唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 0；机械形状由 `verify.py delivery-chain` 核对。
- **Phase 0 出口加一句（适用时）**：歧义扫描与示例映射（适用时）—— 未知度 medium/high 或风险 high/critical 时 `clarify` §2′/§2″ 须齐；机械核 = `verify.py ambiguity-scan`（advisory）。操作步骤唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 0。
- **Phase 1 分步**：设计会话遵守 `templates/design.md` §0 S1–S5；AS 与 design 同轮出口。
- **端到端宽度（参考蜂群交付链，不换底座）**：契约左移、联调回修上限、可选发布校验票见 [`WORKFLOW.md`](WORKFLOW.md) Phase 3；**不得**削弱 G2/可证伪/Maker≠Checker；**不**引入 ACP/Codex 蜂群 runtime。
- **Phase 4 审查意见表态**：未表态的意见视为**未处理** ⇒ 复审不得判 `pass`（回流 Phase 3）。
- 门禁结论的三出口（`pass` / `return`（必须附返工模式）/ `blocked`）及其后果见上节「铁律的约束力延伸」与执行文档。

### 完成判定（五门合取）

门禁结论为 `pass` **必须同时**满足**五门**（**证据 / 独立 / 自洽 / 完整 / 对齐**；定义见 `completion-verification` 规约，本文件**不复制**其定义）；**任一不过 ⇒ 结论不得为 `pass`**。

- **验收覆盖闭包（公共完成路径）**：宣布完成前须按用户已确认验收标准逐项核证据（分母不得漏列；状态复用 `pass`/`fail`/`not_evaluated`/`na`）；正式验收入口 = `flow_gate accept-coverage`（有标准即强制）；`flow_gate done` 在 opt-in（`acceptance_closure: true` 或显式标准台账）时阻断全过宣称。只派缺口返工票。操作落点 = [`WORKFLOW.md`](WORKFLOW.md)；机械接线 = `verify.py acceptance-closure`（advisory）。**不新增 gate-id**。

- **独立验证位**：台账「门禁记录行」新增必填列 `verified`（取值域只有 `{true, false}`）；由**裁判判定**、由**主 Agent 写入**；**执行者不可写**。**`结论 = pass` 且 `verified != true` ⇒ 该门禁不成立**；**缺列 ⇒ 该行无效**。
- **完整性对账**：被审产物集成员的**删除 / 改名须申报**，未申报 ⇒ 判 `drift`（复用既有 drift 五步路由，**不新增机制**）。
- **`pass` 的含义** = 「五门在本门禁覆盖范围内同时成立」，**不得**表述为「没有问题」。
- 五门的定义与分级 = `completion-verification` 规约（唯一权威落点）。
- **对账的机械判据**：由校验器 `completion` 子命令判定（活动 change 的必需产物集 ↔ 申报段；缺失且未申报 ⇒ `FAIL`）；申报段 = 台账的 `### 申报（删除 / 改名）`。
- **分组三态（汇总出口）**：校验器汇总出口按分组给出 `pass` / `fail` / `NOT EVALUATED`（术语定义见 [`docs/glossary.md`](docs/glossary.md)，本文件不复制）；**空组或全跳过 ⇒ `NOT EVALUATED`，不得计入通过**。无活动 change 时业务组即此态，`all` 退出码为 **2**；**CI 不得把 2 当 pass**。判定与机器摘要字段见 `verify-honesty` / `verify-json-summary` 规约；运行方式见 [`WORKFLOW.md`](WORKFLOW.md)「可复跑校验器」。单检查子命令只聚合实际产生检查行的那一段（其检查 PASS ⇒ 退出 0）。

---

## 证据形态（可复跑优先）

**判据的证据必须能在仓库内复跑。** 这是**决策**（要求什么），运行方式见执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的「门禁质量」节。

- **可复跑优先** —— 凡判据**能**写成仓库内脚本的，**必须**写成脚本，并在报告/台账中给出**命令 + 实际输出**；**不得**只留一次性人工命令。
- **证据不得只落在临时目录** —— 凡"字节级未改 / 空差异 / 逐字节一致"类证据，必须由**仓库内脚本**产出。理由：临时目录在会话结束后不可复现，等于该证据不存在。
- **该条堵上的遗留** —— 归档 `review-report.md` 的 **L-12**：「跨 change 只读基线缺失：'字节级未改 / 空差异'类证据落在 `/tmp` 且已清理；`revision` 复算脚本在运行时不可用」。基线快照与复算脚本自此都是**仓库产物**。
- **与 preflight 的分工** —— preflight 做"存在性核对"，本条管"判据证据的形态"，两者都不做语义判断。

> ⚠️ 本节的纪律**不改变任何门禁的分级或产物集**，也不新增门禁；它只约束**证据以什么形态存在**。

---

## 工具取证卫生（硬约束）

**准备调用 Shell，或执行仓库/约定脚本（含 `verify.py`、`sdd-verify.sh`、`flow_gate` 等）时，必须遵守取证卫生。** 这是**硬约束**（非建议）：违反 = 取证过程不合格；不得把无信息增益的多余 Shell，或 `spawn Aborted` 空转，当作已取证。

- **决策（本节）**：何时必须遵守、违反后果、与门禁分级的关系。
- **操作（唯一权威落点）**：[`WORKFLOW.md`](WORKFLOW.md)「工具取证卫生（Shell / 脚本触发前）」——够用即停、溯源按需、文件事实优先非 Shell、Aborted 至多一次短重试后换路径。
- **强制边界**：本条经 core 规则包每阶段注入（`flow_gate` → `compose_pack`）对 Agent **强制生效**；**不**声称能 hook Cursor 的 Shell 进程或修复 `failed to spawn: Aborted` 根因。
- **不新增 gate-id**，**不改变**现有 fatal/advisory 分级或被审产物集；**不削弱** Pass-state「命令+输出」义务，只禁止无信息增益的多余 Shell。

---

## 判据可达性（**判据存在 ≠ 判据会被执行**）

**为什么**：判据做齐「规则层声明 + 校验器实现 + 规约指派」三层，**仍可能一次也不被执行** —— 因为没有人被告知去跑它。实证：两个 change 把判据做齐三层，却都**没接进「人怎么知道要跑它」的入口**（命令表缺 4 条子命令、Phase 2 检查项 0 处提及闭包核对）；而两轮的 ticket 都写明了「接入入口」，**却没有任何判据核对接线** ⇒ **同一缺陷类在被修复它的两个 change 里各复发一次**。

**义务**：凡**新增校验器判据**，**必须**同时接进两个入口 ——

1. **执行文档的命令表**（承载「可复跑校验器核对入口」的那张表）；
2. **该判据所指阶段的检查项段**（规约的「验证阶段」列指向哪个阶段，那个阶段的检查项就要指向它）。

**判据的现状（必须如实登记，不得表述为已完整覆盖）**：**仅入口 ① 有机械判据**（由校验器的专用子命令判定「子命令集合 ↔ 命令表行集合」的双向差集）；**入口 ② 目前只有声明、没有机械判据** —— 因为「验证项 → 检查项」的可解析映射尚未定义（属独立议题）。该限制**必须**作为**原理上限**显式登记并附触发条件（**触发条件 = 下一次出现「判据未接进检查项」时**）。

> **禁止**把本条表述为「判据可达性已由机械判据完整覆盖」 —— 那是把**已知的判据缺口**伪装成**已覆盖**。

---

## 审查范围的排他声明（Phase 4 必填）

**为什么**：门禁结论的值域只有 `pass` / `return-to-phase-3`。而 Phase 4 的实际覆盖范围是**有限的** —— 它审「编码规范与坏味道」（Standards 轴）、「规约符合度、遗漏功能、scope creep」（Spec 轴）与「ADR 一致性、边界、数据所有权、失败模式、安全与可运维性」（Architecture & Risk 轴），但**不覆盖**正确性缺陷、安全专项测试/渗透测试与性能退化的判定。报告若不声明这一点，下游会把 `pass` 误读为"代码没问题"。

**要求**（操作步骤见执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的 Phase 4）：

- 三轴报告**每轴必须含一段「本轴未覆盖」**，逐条列出**不由本轴判定**的问题类别，并指明其应走的通道。
- **通道枚举只允许已定义的角色或流程**：架构体检（独立流程）/ 三轴的另一轴 / 性能基准支援角色（只出证据、不评判）。**禁止**把"普通审查""独立测试"等**未定义**的名目列为通道 —— 指向不存在的通道等同掩盖缺口（与「幽灵引用清零」同一纪律）。
- **已知空白不得掩盖**：**正确性缺陷**在本流水线**无归属角色**（属规约集登记的**已知空白**，触发条件 = 为其设立角色的 change 被提出时）；**安全漏洞**由 Architecture & Risk 轴做架构级检查，但**不替代**安全专项测试/渗透测试；**性能退化**虽有性能基准支援角色，但其**只出证据、不评判** ⇒ 该类别的**判定**同样无归属角色。报告**必须**照此写明，**不得**① 指向未定义通道；② 以"已覆盖"表述默示该项已审；③ 省略不提。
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

## 公共派发条件（跨宿主 / 跨模型 · 决策）

**同一业务状态 → 同一下一步**；不按模型名/强弱/供应商分支。宿主差异只留在弹窗/聊天/审批/恢复适配层。

| 状态 | 下一步 |
|------|--------|
| 仓库可查明 | 先查，不提问（`LOOKUP_REPO`） |
| 影响验收且需用户取舍 | 立即问（`ASK_USER`）；不得把推荐当已确认事实派下游 |
| 须先审批 | 保存澄清题；批准后恢复**同一题**（`SAVE_PENDING_THEN_APPROVE` → `RESUME_SAME_QUESTION`） |
| 信息充分 | 直接推进（`PROCEED`）；无最低提问数 |

决策类型区分：`business_clarification` / `plan_start_approval` / `implementation_authorization`。登记分栏：`user_confirmed` / `keep_status_quo` / `impl_suggestion`。票与验收须 `decision_refs` **且** boundary 一致（`verify.py decision-consistency`）。`/sdd` 正常路径按动作显式请求规则包 `slim`；`flow_gate` 默认 `full` 保持兼容。机械入口 = `decision_ctl next-step` / `resume-check --restore` / `flow_gate --profile slim`；操作落点 = [`WORKFLOW.md`](WORKFLOW.md)。

## 意图预检与追踪（Phase 0 · 决策）

**为什么**：工作流精于校验「已声明的东西是否合规」，但需求入口常把「用户真正要的业务结果」「未说出口的约束」「高风险未知」漏在聊天里。结果是下游按字面方案实现，验收时才发现做错对象。本节只定**谁、何时、什么形态、什么分级**；操作步骤的唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 0。

**谁**：Phase 0 `product-manager` 主责产出；Phase 1 `engineering-software-architect` 消费并核对；Phase 2 / Phase 4 的裁判在报告中核对追踪链；主 Agent 负责把结论写入台账（专家不写门禁记录行）。

**何时**：**每个**新需求（含轻量变更）以及恢复中的 change，在 grilling / 设计之前。轻量变更用**精简卡**，不得以「轻量」为由跳过未知与风险。

**记录落点（复用现有产物，不另建第二状态源）**：

| 事实 | 落点 |
|------|------|
| 业务结果 / 角色与流程 / 约束与非目标 / 事实·推断·假设 / 未决决策 / 风险 / 验收与测试维度 / 风险档位 | `clarify.md §0″ 意图理解卡` |
| `INT-* → REQ-*` 映射 | `requirement-trace.md` 的 `## 0. 意图 → 需求映射` |
| 风险信号与档位证据 | `risk-profile.md` |
| 分布式/并发场景推导 | `test-strategy.md` §4‴（`concurrency-distributed=是` 时强制） |

**来源分离（硬约束）**：`已确认事实` / `Agent 推断` / `待确认假设` 三者必须分开；**Agent 推断不得写成用户确认**。推断须附验证方式，或转为 `A-id` 假设 / `Q-id` 未决问题。高风险未知项**不得**被默认忽略或标成「已关闭」；按现有风险流程升级为决策、假设或 `blocked`。

**澄清问题策略（硬约束）**：

1. 只问答案会改变**业务行为、架构选型、风险等级或验收结果**的问题；
2. 一次聚焦一个关键决策，并说明不同答案的后果；
3. 仓库 / 文档 / 测试 / CodeGraph 能回答的事实先查，不让用户重复提供；
4. 非阻塞细节记为**有来源的假设**，不得写成用户确认的事实；
5. 高风险未知项按风险流程升级或 `blocked`，不得静默放过；
6. 轻量变更使用精简记录，不强制所有变更填写完整重型文档。

**追踪链**：`用户意图（INT-*） → 需求/验收（REQ-* / AS-*） → 架构决策/选型（design / ADR / selection） → 任务（T-*） → 测试与证据`。重要需求必须有稳定 ID 与可追踪来源；每个关键假设、风险和待决策项必须有状态（已确认 / 已接受 / 待确认 / 阻断 / 不适用）与理由。机械可验证的字段与关联由 `verify.py intake` / `trace` / `fault-derivation` 核对（**advisory**；`--strict` 升 FAIL）；语义判断由 Phase 2 / Phase 4 裁判负责，并须给出依据与可复核证据。**不新增门禁**：G0 的 fatal 仍是 clarify/assumptions 形状；意图卡与追踪链目前是 advisory 形状核对。

**评测诚实（防「数据集完整性冒充能力」）**：

- 意图评测数据集 = `eval/intent/datasets/intent-v2`（dev + 冻结输入 holdout）；标签只在评分步骤读取，**不得**进入被测模型输入。
- 缺模型命令/端点、缺输出、缺独立评分或独立性证据 ⇒ **`NOT EVALUATED`**；不得用 runner 自测、样本 hash 校验或旧报告声称意图识别通过。
- 指标**分项报告**（目标/约束、歧义与问题、假设、风险、验收与测试、无依据扩展、不必要追问、路由），**不输出单一综合分**；权限/安全/迁移/分布式/不可逆等硬失败**不得**被其他高分抵消。
- LLM Judge 只有与人工标注对照校准后，才可用于批量评分；未校准时标为**辅助评分**，不得作为独立验收结论。
- 只有**独立运行 + 有效评分 + 改前改后可比较**三者齐备，才可声称意图识别能力提升。现有 holdout 为小样本/smoke test，**不具统计代表性**。

---

## 范围闭包（源材料 → 范围）

**为什么**：本流水线精于校验「**已声明的东西是否合规**」，对「**该声明而没声明**」是盲的。实证：三份外部评估报告共 21 条发现中，**3 条静默丢失** —— 既不在问题陈述、也不在 `Out of Scope` 表，**任何门禁都不报**（质检的「完整性」核对的是 规约↔提案，而"源材料↔提案"无人核对；提案是范围树的根，**根在构造上无人校验**）。

**要求**：若提案声明的范围权威是**可枚举的外部材料**（评估报告 / issue / 上游 spec），则适用以下**五条子判据**，**缺一即闭包不成立**：

1. **整条闭包** —— 源材料条目**必须编号化**，并置于**提案内且机器可读**（作为左集合，使判据**不依赖仓库外文件**）；提案的范围表须逐条覆盖左集合，**双向差集为空**。
   **不可枚举时的降级路径**：输入为散文时，Phase 0 **必须产出**编号化清单并由用户确认 —— **不得**以"输入不可枚举"为由跳过。
2. **叶子粒度** —— 任何**拆分**须给子项**独立编号并回溯父编号**（形如父编号加字母后缀）；范围表按**叶子条目**计数。理由："覆盖该条目"与"覆盖其全部子问题"在集合法下**不可区分**。
3. **交付核对** —— 标注「已交付」的行**必须**给出**交付落点 = change 名 + 该 change 内的编号**；**禁止**只写"已交付"而不给落点（自述必须可被逐条核对）。
4. **推迟升级** —— 同一源条目**连续 2 次**被标为「显式范围外」⇒ **不得再标范围外**，必须就地升级为①**显式裁决请求**或②**已知边界**（须含触发条件）。理由：本判据可防"静默丢失"，但会为"静默无限期推迟"开正门 —— 后者有落点、有登记、看似合规而实际什么也没解决。
5. **原理上限的显式登记** —— 以下两条**不得**被表述为"已由判据覆盖"，**必须**逐条显式登记并附触发条件：① **输入不可枚举** ⇒ 判据前提不成立；② **源材料自身不完整** ⇒ 判据的完备性上限 = 源材料的完备性上限（判据只保证"不丢已发现的"）。

> **判据必须落成脚本**：本节的 1–3 由校验器**判定**、4 由校验器**计数报告**、5 由校验器**核对登记**。**只声明而不脚本化，即复现本条所诊断的缺陷。**
> **本节自身的边界**：闭包只能校验"相对于已枚举集合有没有漏"；**该集合是否完备，只能由集合之外的东西判断** —— 这个人/外部真相即第 5 条的登记对象。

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

### Architecture Health Check（定期 · 独立流程重点）

**Skill:** `improve-codebase-architecture` — 默认热点/点名区域扫描（禁止默认全库），生成 HTML 报告；用户选定候选后：

1. Phase 0：`product-manager` 跑 grilling + domain-modeling 闭环（CONTEXT/ADR offer；ADR conflict 仅在 friction 够大时 reopen）；
2. 形状不清或 Strong 多方案 → `codebase-design` DESIGN-IT-TWICE；
3. 选中候选后、加深 brief 前：**强制**结构影响面证据（`codegraph-impact` / CodeGraph）；操作见执行文档 ⑤′；
4. Phase 1 brief **强制**打开 `DEEPENING.md`（依赖四类 + replace-don't-layer）；跨 seam → W0 L3。

操作步骤权威落点 = [`WORKFLOW.md`](WORKFLOW.md)「独立流程 · 架构健康检查」。HTML/候选 ≠ 完成证据。

### 结构影响面证据（CodeGraph）

> 术语定义见 [`docs/glossary.md`](docs/glossary.md)。本段只定**决策**：谁、何时、什么形态、什么分级。

- **谁**：`engineering-software-architect`（Phase 1 主责；架构体检加深 brief 同）。
- **何时强制（三触发）**：① Seam / 模块边界 / 对外公共接口；② 跨 seam / 新基础设施 / 跨进程；③ 架构体检加深 brief。否则 **N/A + 理由**。
- **证据形态**：可复跑命令 + 实际输出摘要，写入 design 固定节；proposal 可引用模块级结论；**图谱不是 workpad 状态源**；**路径/源码不得进 specs**。
- **迁移契约**：钉死 semver + 仓内 ensure + 项目级 MCP 模板 + 目标仓 init；**不以全局安装为唯一故事**；**不 vendor 引擎源码**。索引：`init` 全量一次，日常增量 sync；**禁止**将全量 `index` 作为 Phase 1 默认步骤。
- **不可用**：未 bootstrap → preflight/blocked；未 init → blocked；MCP 挂 CLI 可用 → CLI 降级；拒装 → **通用兜底命令**（依赖分析 / 契约测试等）+ **实际输出** 写入 `architecture-fitness` §3，并登记遗留风险；兜底与 CodeGraph **皆无** ⇒ `architecture-fitness` 记 ADVISORY（`--strict` FAIL）；**禁止静默伪造成已评估**。
- **G2**：对证据节存在或合法出口的核对为 **advisory**（必须记录，不单独据此判不通过）；机械形状 = `verify.py architecture-fitness`。
- **选型顺序** = 约束 → 本地 → 外查 → 实验；**默认本地优先**；外查必须回答「改变哪个选择」。机械核 = `verify.py selection-order`（advisory）。操作落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 1 ①″。
- **操作步骤**唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md) Phase 1 ①′ / ①″ 与架构体检 ⑤′。

### Wayfinding / Triage（独立流程）

- **Wayfinding**（`wayfinder`）：大雾多会话 → decision map；路清后进入 Phase 0/1，**禁止**直跳 implement。
- **Triage**（`triage`）：外来 issue/PR → agent-ready；不用于契约票。

---

## Routing Rules

> **路由的前提**：任何派发前必须先完成 `preflight`（技能 / 专家 / 上游产物三项校验）与 `reconcile`（基准哈希比对）—— 见执行文档「阶段进入协议」与「门禁质量」两节。**preflight 任一不过 ⇒ 拦截并停在当前阶段**（报告并停下，可转 `blocked`），不得派发。

| Situation | Route to |
|-----------|----------|
| New idea / change request | Phase 0 → `product-manager` |
| Aligned requirements | Phase 1 → `engineering-software-architect`（主责）+ `testing-acceptance-author`（协同：清单+样本）+ `testing-acceptance-adversary`（协同：缺口攻击；Maker≠Checker） |
| Spec + contract ready | Phase 2 → `project-manager-senior` |
| QC approved | Phase 3 → FE/BE 提交主责 → `testing-integration` →（失败）`integration-diagnosis` →（声明发版）`release-verification` |
| Code committed | Phase 4 → `engineering-code-reviewer` |
| Review passed | Phase 5 → `engineering-technical-writer` |
| Bug during dev | `testing-reality-checker`（诊断）→ Phase 3（修复） |
| Architecture debt | `improve-codebase-architecture` → Phase 0（含 DEEPENING / design-it-twice 纪律） |
| Foggy multi-session effort | `wayfinder` → 路清后 Phase 0/1（禁止直跳 Phase 3） |
| External issues/PRs backlog | `triage` → ready-for-agent 后再入主流程 |
| Spec out of sync | `opsx-sync` directly |
| Phase routing / handoff | `agents-orchestrator`（只路由）；便携交接用 skill `handoff`，流水线内续跑用 workpad |
| Human-only provisioning while blocked | `wizard`（挂在 blocked 三段式 brief 的「需要人做什么」） |
| User asks for PR body | `pr` |
| Session/env retrospective | `retro`（advisory；改环境不改业务） |
| Explicit parallel integration-branch build | `implement-spec`（**非默认**；见下方约束） |
| **preflight 不过**（技能 / 专家 / 上游产物任一缺失或为空） | **拦截并停在当前阶段**：报告并停下（可转 `blocked`），**不派发**、不自动修正 |

### 多行命中的消解规则（Routing Rules 表的配套约束）

路由规则表按"情境"关键词路由，**多行可同时命中**（例如「开发中的 bug」与「架构债」—— 一个 bug 的根因可以是架构债；「规约不同步」也可与上二者并存）。**禁止**保留"多行同时命中而处置未定义"的形态。消解规则如下：

1. **主处置 = 最具体的那一行** —— 按处置动作**最窄**的行执行（例：诊断与修复一个具体 bug 比"架构体检"具体）。具体性判定须可被第三人复核：**动作范围更窄者更具体**。
2. **其余命中的行不得静默丢弃** —— 须登记为**并行轨道**（通常在本 change 收尾后另行发起），登记位置 = 台账的进度条目或 `Confusions` 段。**静默丢弃即违规。**
3. **处置冲突时以更保守者为准** —— 若两行给出的处置指向**不同阶段**（如一行要求退回 Phase 0、一行要求继续 Phase 3），以**退回更早阶段**者为准；该选择须记入台账并给出理由。

> 本节的约束力与路由表同级；`V8-R3-1` 核对其存在性。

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

### 专家清单（17 个）

专家定义在 `.opencode/agents/`（来自 agency-agents-zh 精选 + 本仓库自建），全部 `mode: subagent`：

| Slug | 人设 | 流水线角色 |
|------|------|-----------|
| `agents-orchestrator` | 智能体编排者 | 全流程路由（不干活） |
| `product-manager` | 产品经理 | Phase 0 对齐 + **需求拆解** |
| `engineering-software-architect` | 软件架构师 | Phase 1 设计 & 规约（条件强制契约/DDL） |
| `testing-acceptance-author` | 验收样本作者 | Phase 1 设计 & 规约 —— **协同产出者**（等价类清单 + 验收样本集）⚠️ **本仓库自建** |
| `testing-acceptance-adversary` | 验收对抗者 | Phase 1 设计 & 规约 —— **协同产出者**（缺口攻击清单；与样本作者 Maker≠Checker）⚠️ **本仓库自建** |
| `project-manager-senior` | 高级项目经理 | Phase 2 方案质检（只审） |
| `engineering-frontend-developer` | 前端开发者 | Phase 3 实现（前端切片）—— **提交主责** |
| `engineering-backend-architect` | 后端架构师 | Phase 3 实现（后端切片）—— **提交主责** |
| `testing-integration` | 测试一体化 | Phase 3 —— L2/L3 生成·执行·报告·缺陷（不写 `verified`）⚠️ **本仓库自建** |
| `integration-diagnosis` | 联调诊断 | Phase 3 —— L2/L3 失败回流（与 reality-checker 分流）⚠️ **本仓库自建** |
| `release-verification` | 发布校验 | Phase 3 —— **声明触发**的发版检查/冒烟 ⚠️ **本仓库自建** |
| `engineering-git-workflow-master` | Git 工作流大师 | Phase 3 支援（按需）—— 提交规范的**支援**角色（主责 = 该 ticket 的实现专家） |
| `engineering-code-reviewer` | 代码审查员 | Phase 4 审查（只审；**不**改为测试执行） |
| `testing-api-tester` | API 测试员 | Phase 4 证据支援（按需） |
| `testing-performance-benchmarker` | 性能基准师 | Phase 4 证据支援（按需） |
| `testing-reality-checker` | 现实检验者 | Bug 诊断（只诊断；**已实现行为缺陷**诊断单的唯一归属角色） |
| `engineering-technical-writer` | 技术文档工程师 | Phase 5 归档 & 同步 |

> ⚠️ 只安装本清单列出的专家。**不要全量安装上游专家库** —— 会稀释 Agent 匹配命中率。

### Command 式动态派发（支援角色 + 跨阶段回流）

> **机器可读行**（`row-id` / `event` / `expert` / `priority` / `kind` / `trigger`）的唯一权威落点 = **配置清单** `dispatch_table`。本段只定**决策语义**，不复制行正文。操作步骤见 [`WORKFLOW.md`](WORKFLOW.md)「Command 式动态派发」。术语见 [`docs/glossary.md`](docs/glossary.md)。

**裁决权**：只有**主 Agent** 可发出「下一跳 Command」并写入台账；`agents-orchestrator` 与其它专家可建议，**不得**自行改下一跳。

**覆盖（V1）**：阶段内支援角色 + 跨阶段回流下一跳。**不**改变 Phase 0–5 主责路由表；**不**把 wayfinder / triage / 架构体检吞进派发表（仍走 Routing Rules）。

**匹配与多命中**：主 Agent 按当前事件/状态匹配派发表；多行命中时只对 **priority 数值最小** 的一条发出生效 Command；其余命中必须写入台账「待派 / 并行轨道」，**禁止静默丢弃**。仍服从 **WIP=1 / 串行派发**。

**Command 必填字段**：`row-id`（∈ 派发表）+ 目标 `expert` + `event`（或等价状态摘要）。

**分级纪律**：

- 「是否应当触发」某支援行 = **advisory**（须在台账记录本次是否触发及依据；不阻断 pass）—— 不可复算的判断不得设成 fatal。
- 「表外派发 / Command 缺字段 / `row-id` ∉ 表」= 由校验器 `dispatch` **形状核对**抓取（可复算）；规程上视为非法派发，不得伪称合规。

**旧「按需」触发表**：已并入 `dispatch_table`，**不再**在本文件维护第二份正文。

### 技能清单（33 个技能 = 24 个上游内嵌技能 + 5 个 OpenSpec 自带技能 + 4 个本仓自建技能）

**口径**：技能 = `.opencode/skills/` 下的**技能目录**；`.opencode/skills/UPSTREAM.md`（技能库同步记录）是清单文件，**不是技能，不计入数量**。
技能库正文保持上游快照原样，本流水线**不改写上游技能正文**（新字段与本仓自建技能只定义在规则层 / `.opencode/skills/<自建>/`）。

**24 个上游内嵌技能**（Matt Pocock 方法论，中文版；快照与增量说明见 [`.opencode/skills/UPSTREAM.md`](.opencode/skills/UPSTREAM.md)）：

| 技能 | 类型 | 使用方 |
|-------|------|---------|
| `grill-with-docs` | User-invoked | `product-manager`（Phase 0） |
| `domain-modeling` | Model-invoked | `product-manager`（Phase 0） |
| `research` | Model-invoked | `engineering-software-architect`（Phase 1） |
| `codebase-design` | Model-invoked | `engineering-software-architect`（Phase 1；含 DEEPENING / DESIGN-IT-TWICE） |
| `to-spec` | User-invoked | `engineering-software-architect`（Phase 1） |
| `to-tickets` | User-invoked | `engineering-software-architect`（Phase 1→3 契约） |
| `tdd` | Model-invoked | 实现专家（Phase 3） |
| `implement` | User-invoked | 实现专家（Phase 3 **默认**） |
| `implement-spec` | User-invoked | Phase 3 **非默认**并行编排（见下方约束） |
| `code-review` | User-invoked | `engineering-code-reviewer`（Phase 4） |
| `diagnosing-bugs` | Model-invoked | `testing-reality-checker`（Bug 诊断） |
| `improve-codebase-architecture` | User-invoked | 架构体检（独立流程 · 重点） |
| `pr` | User-invoked | Phase 4 后写 PR body（用户要开 PR 时） |
| `retro` | User-invoked | Phase 5/失败后 advisory（改环境） |
| `triage` | User-invoked | 外来请求独立流程 |
| `wizard` | Model-invoked | blocked 人机步骤 |

**跨阶段稳定性护栏**（上游内嵌子集，按挂载点列出）：

| 技能 | 挂载点 |
|-------|--------|
| `resolving-merge-conflicts` | Phase 3 按需 |
| `setup-pre-commit` | 项目初始化（一次） |
| `handoff` | 跨 harness/目录/同事/旁路（≠ workpad 干净交接） |
| `wayfinder` | 大雾规划独立流程 |
| `prototype` | Phase 0 ungrillable / wayfinder 配套 |
| `writing-for-agents` | Phase 0/1/5 文档规范 |
| `grilling` | Phase 0 依赖（访谈原语） |
| `setup-matt-pocock-skills` | 初始化 tracker / labels |

**`implement-spec` 约束（非默认）**：仅当用户**显式**要求整 spec 并行 integration-branch 时启用。必须同时满足：① 每个 implementer worktree/票仍遵守 Pass-state（命令+输出进台账）② 实现者**不得**自填 `verified` / 自签 G3 ③ 默认路径仍是串行 `/opsx-apply` + WIP=1。违反任一条件 → 主 Agent 拒绝启用并退回 `implement`。

> 专家回答「我是谁」，skill 回答「我怎么干活」—— 两层互补，不冲突。
> ⚠️ 技能已内嵌，勿再运行 `npx skills add`（双装会导致技能重复）。

**5 个 OpenSpec 自带技能**：`openspec-explore` / `openspec-propose` / `openspec-apply-change` / `openspec-archive-change` / `openspec-sync-specs`（命令入口见下方命令表）。

**4 个本仓自建技能**：

| 技能 | 使用方 | 说明 |
|------|--------|------|
| `codegraph-impact` | `engineering-software-architect`（Phase 1 / 架构体检） | 结构影响面（桥接钉死版本 CodeGraph CLI/MCP；**不** vendor 引擎源码） |
| `cross-capability-probe` | `product-manager`（Phase 0） | **User-invoked** `/cross-capability-probe`；跨能力业务交互探针（WHEN→THEN / Policy；**不**替换 grill-with-docs） |
| `business-closed-loop-check` | `testing-integration`（Phase 3 闭环门闩） | **User-invoked** `/business-closed-loop-check`；业务闭环 hop 取证（WIRED/BROKEN；CodeGraph；Existence≠Integration） |
| `tdd-readability` | 实现专家（Phase 3，与 `tdd` 并联必读） | RGR 重申 + 构造/Fixture 软预算与正反例；挂钩 `codebase-design`；**非** pinned |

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
         └── .opencode/skills/*（33 个技能：24 上游内嵌 + 5 OpenSpec 自带 + 4 本仓自建）
         │
         └── 所有产物回流主 Agent，由主 Agent 统一汇总交付
```

用户永远不需要切换 Agent 或直接与专家对话；`@slug` 直呼仅用于调试目的。


---

## 统一人工决策与交互审批（决策层 · 全阶段）

**为什么**：流水线此前只有 `/sdd` 首次 bootstrap 的审批档案，专家在运行中发现核心决策时没有统一的「暂停 → 宿主原生交互 → 真实授权 → 恢复」机制。规则文本不能保证执行；未获批的任务必须由程序化 Decision Gate 挡住。

**架构强制（宿主无关、可插拔）**：Decision Policy Engine（判级）、Decision Broker（请求生命周期）、Host Interaction SPI（标准接口）、Host Adapter Registry（注册/发现/路由）、Capability Probe（真实能力探测）、Decision State Machine、Decision Evidence Store（签名/哈希链证据）、Workflow Resume、Decision Gate。工作流核心**不得**依赖某个宿主的工具名、专有 API 或 SDK；宿主适配逻辑**不得**散落在专家提示词或阶段脚本。

**决策等级**：`L1` 专家自主（不打扰用户）；`L2` 命中风险/冲突/授权条件时人工；`L3` 强制人工、不得绕过。触发点矩阵的唯一数据落点 = [`templates/decision-matrix.json`](templates/decision-matrix.json)。

**宿主能力等级**：`H3` 原生结构化弹窗 / `H2` 原生交互提问 / `H1` 结构化聊天或终端 / `H0` 无可靠通道。优先最高等级；H0 必须阻塞；降级必须显式记录；**禁止**用 CLI 文本、Markdown 或 JSON 文件冒充原生弹窗，**禁止**虚构不存在的工具名。

**强制边界**：未获真实用户响应 ⇒ 状态停留 `PENDING/PRESENTED`，下游任务与阶段门禁**不得**推进；宿主 Agent 未执行交互也一样（Gate 不看自然语言承诺，只看决策证据）。L3 审批须绑定 `input_hash`/`gate_hash`；哈希漂移 ⇒ 旧审批作废。`native-tool`/`host-bridge` 响应须回显 challenge；Agent 来源（`agent-mediated`）不得用于 L3。宿主切换不得使 pending 变成 approved，也不得提权。

**证据诚实**：真实宿主 UI 与真实用户响应必须另附证据；未安装/无法操作 ⇒ `NOT_EVALUATED`。**不得**用 Mock、截图拼接或 `popup_verified=true` 字段冒充。`popup_verified` 只表示经真实弹窗 smoke；本体系新增证据字段一律以 `decision_ctl verify` / 决策证据存储为准。

**唯一权威落点**：机制术语见 [`docs/glossary.md`](docs/glossary.md)；操作步骤与宿主协议见 [`WORKFLOW.md`](WORKFLOW.md) 的 Phase 3「人工决策门禁」；代码入口 = `scripts/decision_ctl.py` / `scripts/wf/decision/`；机械核 = `python3 scripts/verify.py decision`（advisory；`--strict` 升 FAIL）。
