# Resolved rule pack — phase 0（Phase 0 对齐）

> 本文件由 scripts/rules_pack.py 从权威规则集组装；不要手改。
> 权威源：AGENTS.md / WORKFLOW.md / docs/glossary.md；派生规则见 docs/ext/rule-packs.md。

## 来源清单

- AGENTS.md#四条铁律 → core
- AGENTS.md#门禁分级（fatal / advisory）：判定规则与适用范围 → core
- AGENTS.md#证据形态（可复跑优先） → core
- AGENTS.md#工具取证卫生（硬约束） → core
- AGENTS.md#判据可达性 → core
- AGENTS.md#阶段上下文清单 → core
- AGENTS.md#阶段执行细节（不在本文件） → core
- WORKFLOW.md#阶段进入协议（唯一派发入口） → core
- WORKFLOW.md#工具取证卫生（Shell / 脚本触发前） → core
- WORKFLOW.md#门禁质量（preflight 校验、门禁清单与超时预算） → core
- docs/glossary.md#状态机语义 → core
- docs/glossary.md#门禁质量 → core
- docs/glossary.md#工具取证卫生 → core
- templates/context-manifest.yaml → core
- AGENTS.md#Pipeline Overview → phase 0
- AGENTS.md#访谈口径与提问质量（Phase 0） → phase 0
- AGENTS.md#Routing Rules → phase 0
- WORKFLOW.md#Phase 0: 对齐 (Alignment) → phase 0
- templates/requirements-decomposition.md → phase 0
- templates/clarify.md → phase 0
- templates/assumptions.md → phase 0
- templates/open-questions.md → phase 0
- docs/ext/risk-profiles.md → phase 0
- templates/risk-profile.md → phase 0

---

<!-- source: AGENTS.md :: 四条铁律 (core) -->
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


<!-- source: AGENTS.md :: 门禁分级（fatal / advisory）：判定规则与适用范围 (core) -->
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
| **advisory —— 12 类** | `GA` 架构体检（独立流程）、`GB` 台账 `Confusions` 段的内容质量、`GC` 新术语是否已入词汇表、`intake` 需求画像/REQ 条目与类型驱动必答维度（`verify.py intake`；默认 ADVISORY，`--strict` 升 FAIL）、`trace` REQ→设计/任务/AS/测试/证据追溯（`verify.py trace`；默认 ADVISORY，`--strict` 升 FAIL）、`architecture-fitness` 高优 QAS fitness / Seam 影响面 / ADR 一致性（`verify.py architecture-fitness`；默认 ADVISORY，`--strict` 升 FAIL）、`test-evidence` 测试执行证据 / coverage passing↔test-results（`verify.py test-evidence`；默认 ADVISORY，`--strict` 升 FAIL）、`quality-metrics` 代码质量度量行（`verify.py quality-metrics`；默认 ADVISORY，`--strict` 升 FAIL）、`ambiguity-scan` 歧义扫描/示例映射/问题召回双统计（`verify.py ambiguity-scan`；默认 ADVISORY，`--strict` 升 FAIL）、`implement-trace` 实现票三动作（改前读路径 / 改中真实入口 / 改后可用可读；`verify.py implement-trace`；默认 ADVISORY，`--strict` 升 FAIL）、`selection-order` 选型顺序四步闸（约束→本地→外查→实验；`verify.py selection-order`；默认 ADVISORY，`--strict` 升 FAIL）、`fault-derivation` 结构性风险故障推导 / 反向验证（`verify.py fault-derivation`；默认 ADVISORY，`--strict` 升 FAIL） |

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

- **独立验证位**：台账「门禁记录行」新增必填列 `verified`（取值域只有 `{true, false}`）；由**裁判判定**、由**主 Agent 写入**；**执行者不可写**。**`结论 = pass` 且 `verified != true` ⇒ 该门禁不成立**；**缺列 ⇒ 该行无效**。
- **完整性对账**：被审产物集成员的**删除 / 改名须申报**，未申报 ⇒ 判 `drift`（复用既有 drift 五步路由，**不新增机制**）。
- **`pass` 的含义** = 「五门在本门禁覆盖范围内同时成立」，**不得**表述为「没有问题」。
- 五门的定义与分级 = `completion-verification` 规约（唯一权威落点）。
- **对账的机械判据**：由校验器 `completion` 子命令判定（活动 change 的必需产物集 ↔ 申报段；缺失且未申报 ⇒ `FAIL`）；申报段 = 台账的 `### 申报（删除 / 改名）`。
- **分组三态（汇总出口）**：校验器汇总出口按分组给出 `pass` / `fail` / `NOT EVALUATED`（术语定义见 [`docs/glossary.md`](docs/glossary.md)，本文件不复制）；**空组或全跳过 ⇒ `NOT EVALUATED`，不得计入通过**。无活动 change 时业务组即此态，`all` 退出码为 **2**；**CI 不得把 2 当 pass**。判定与机器摘要字段见 `verify-honesty` / `verify-json-summary` 规约；运行方式见 [`WORKFLOW.md`](WORKFLOW.md)「可复跑校验器」。单检查子命令只聚合实际产生检查行的那一段（其检查 PASS ⇒ 退出 0）。

---


<!-- source: AGENTS.md :: 证据形态（可复跑优先） (core) -->
## 证据形态（可复跑优先）

**判据的证据必须能在仓库内复跑。** 这是**决策**（要求什么），运行方式见执行文档 [`WORKFLOW.md`](WORKFLOW.md) 的「门禁质量」节。

- **可复跑优先** —— 凡判据**能**写成仓库内脚本的，**必须**写成脚本，并在报告/台账中给出**命令 + 实际输出**；**不得**只留一次性人工命令。
- **证据不得只落在临时目录** —— 凡"字节级未改 / 空差异 / 逐字节一致"类证据，必须由**仓库内脚本**产出。理由：临时目录在会话结束后不可复现，等于该证据不存在。
- **该条堵上的遗留** —— 归档 `review-report.md` 的 **L-12**：「跨 change 只读基线缺失：'字节级未改 / 空差异'类证据落在 `/tmp` 且已清理；`revision` 复算脚本在运行时不可用」。基线快照与复算脚本自此都是**仓库产物**。
- **与 preflight 的分工** —— preflight 做"存在性核对"，本条管"判据证据的形态"，两者都不做语义判断。

> ⚠️ 本节的纪律**不改变任何门禁的分级或产物集**，也不新增门禁；它只约束**证据以什么形态存在**。

---


<!-- source: AGENTS.md :: 工具取证卫生（硬约束） (core) -->
## 工具取证卫生（硬约束）

**准备调用 Shell，或执行仓库/约定脚本（含 `verify.py`、`sdd-verify.sh`、`flow_gate` 等）时，必须遵守取证卫生。** 这是**硬约束**（非建议）：违反 = 取证过程不合格；不得把无信息增益的多余 Shell，或 `spawn Aborted` 空转，当作已取证。

- **决策（本节）**：何时必须遵守、违反后果、与门禁分级的关系。
- **操作（唯一权威落点）**：[`WORKFLOW.md`](WORKFLOW.md)「工具取证卫生（Shell / 脚本触发前）」——够用即停、溯源按需、文件事实优先非 Shell、Aborted 至多一次短重试后换路径。
- **强制边界**：本条经 core 规则包每阶段注入（`flow_gate` → `compose_pack`）对 Agent **强制生效**；**不**声称能 hook Cursor 的 Shell 进程或修复 `failed to spawn: Aborted` 根因。
- **不新增 gate-id**，**不改变**现有 fatal/advisory 分级或被审产物集；**不削弱** Pass-state「命令+输出」义务，只禁止无信息增益的多余 Shell。

---


<!-- source: AGENTS.md :: 判据可达性 (core) -->
## 判据可达性（**判据存在 ≠ 判据会被执行**）

**为什么**：判据做齐「规则层声明 + 校验器实现 + 规约指派」三层，**仍可能一次也不被执行** —— 因为没有人被告知去跑它。实证：两个 change 把判据做齐三层，却都**没接进「人怎么知道要跑它」的入口**（命令表缺 4 条子命令、Phase 2 检查项 0 处提及闭包核对）；而两轮的 ticket 都写明了「接入入口」，**却没有任何判据核对接线** ⇒ **同一缺陷类在被修复它的两个 change 里各复发一次**。

**义务**：凡**新增校验器判据**，**必须**同时接进两个入口 ——

1. **执行文档的命令表**（承载「可复跑校验器核对入口」的那张表）；
2. **该判据所指阶段的检查项段**（规约的「验证阶段」列指向哪个阶段，那个阶段的检查项就要指向它）。

**判据的现状（必须如实登记，不得表述为已完整覆盖）**：**仅入口 ① 有机械判据**（由校验器的专用子命令判定「子命令集合 ↔ 命令表行集合」的双向差集）；**入口 ② 目前只有声明、没有机械判据** —— 因为「验证项 → 检查项」的可解析映射尚未定义（属独立议题）。该限制**必须**作为**原理上限**显式登记并附触发条件（**触发条件 = 下一次出现「判据未接进检查项」时**）。

> **禁止**把本条表述为「判据可达性已由机械判据完整覆盖」 —— 那是把**已知的判据缺口**伪装成**已覆盖**。

---


<!-- source: AGENTS.md :: 阶段上下文清单 (core) -->
## 阶段上下文清单

每个阶段派发前，主 Agent 必须按 `templates/context-manifest.yaml` 解析本阶段的**必读 / 禁读 / 可写 / 上游产物 / 预算**，并写入 task brief。

- **禁读是硬约束**：实现者的中间推理不得进入评审上下文；其他审查轴的草稿不得互相污染。
- **评审独立**：Phase 2 / Phase 4 **默认**新 context / 新 subagent（`isolation=new-context`）；无法隔离时报告必须声明 `isolation=degraded`（未独立/已降级）。QC 报告形状以 `templates/qc-report.md` 为准（含语义对抗三节填空纪律）。
- **无记忆子代理审核（无法开新会话时）**：审核者确认无法自行开全新会话时，主 Agent 必须发起 L3 `independent_review_delegation` 决策并等待用户弹窗批准；批准后只能启动**无记忆子代理**，其输入严格限于主 Agent 的 task brief + 共享文档清单（含文件 sha256），不得继承当前会话上下文/历史。报告必须写 `review_mode=delegated-no-memory-subagent`、`delegation_decision=<id>`、`context_inheritance=none`、`shared_inputs`；缺少任一字段 ⇒ 报告不成立。该模式不得表述为“全新独立会话”。
- **生成器 ≠ 批评者**：QC / Review 优先独立 subagent；有条件时可换模型，不作硬门禁。
- **spike 隔离**：W0 / 可行性探针使用独立 worktree；spike 代码可丢弃或带证据晋升。
- 本清单是输入声明，不是第二状态源；状态仍只在 workpad。


<!-- source: AGENTS.md :: 阶段执行细节（不在本文件） (core) -->
## 阶段执行细节（不在本文件）

各阶段的**执行步骤、阶段进入协议（preflight → reconcile → 派发）、产物落点、出口条件（含写入基准哈希）**属"怎么做"，
唯一权威落点 = [`WORKFLOW.md`](WORKFLOW.md)。本文件只保留**决策**：上一节的阶段路由表、上一节的七个事实落点表、下方四条铁律与 Routing Rules。

专家自身"只做什么 / 不做什么"的硬约束的唯一权威落点 = `.opencode/agents/*.md` 末尾的「🚧 职责边界」（本文件不复制）。

---


<!-- source: WORKFLOW.md :: 阶段进入协议（唯一派发入口） (core) -->
## 阶段进入协议（唯一派发入口）

### 首次启动 bootstrap（`/sdd` Step 0）

每个项目首次进入 `/sdd`（或宿主变化/profile 失效）先执行：

```bash
python3 <WORKFLOW_ROOT>/eval/intent/runner/intent_gate.py bootstrap --target . --action request --runner '<runner>'
```

- 输出 `PENDING` + `host-popup`：Agent **必须**用宿主结构化提问工具让人类选择
  “批准/拒绝审批通道”并确认 reviewer；批准后执行
  `bootstrap --target . --action confirm --reviewer '<human>' --decision approve --smoke-ok --runner '<runner>'`。
  未实际完成弹窗 smoke 不得写 `READY`。
- `PENDING` + `fallback`：不弹窗；展示 `.flow/approval-profile.json`，人类确认后执行
  `bootstrap --target . --action confirm --reviewer '<human>' --decision approve --runner '<runner>'`
  （不要 `--smoke-ok`），按 gate-request + CLI 处理。
- `BLOCKED`（CI/无人类）：停止，不得继续派发。
- 宿主变化：`bootstrap --force` 重建；不得沿用旧 profile。
- 身份：默认 `--identity-verifier none` ⇒ `identity_verified=false`；强身份用
  `hmac|command|oidc|github` + `--identity-token`，并要求 `--require-verified-identity`。
- 后续 gate 读取 `.flow/approval-profile.json`；profile 不是 workpad 状态源。


任何阶段派发**必须且只能**经由本协议；动作序列固定为 **preflight → reconcile → 派发**，顺序不可交换、不可省略。

**不存在旁路派发**：既不经过 preflight 也不经过 reconcile 的派发视为**无效**，其产出不得进入下游门禁。

**不承认自发声明的偏离**：任何由产物自行声明的"偏离元数据字段"（例如自述"轻量路径：不启动门禁"的执行路径标记）**不构成**合法的流程切换依据 —— 该字段在规则文档 / 本文件 / 配置清单 / 词汇表中**无定义**即视为无效。**规则变更类 change 一律走完整流水线**（含 Phase 2 质检与 DoD 的运行时副本同步条），不得以该字段跳过任何门禁。

- **未定义字段的检查义务**：凡出现**流程切换性质**的元数据字段，须检索其在上述四处是否有定义；无定义 ⇒ 判为无效并登记（见本 change 的规约集登记项）。
- **若未来确需合法的轻量路径**：**必须**以 change 形式定义它（适用范围 / 判定条件 / 记录要求），**不得**由产物自行声明。

本协议的**骨架只在本节定义一次**；`preflight` 的校验内容与门禁分级 / 超时预算见下方「门禁质量」一节（此处**只引用，不复制**）。

### reconcile：比对语义（三分支，全部由规则给定）

每次阶段派发**前**，必须比对：**本次读到的上游产物集内容哈希** 与 **上游门禁通过时记录在台账中的基准哈希**。

1. 哈希**相等** → 允许派发；
2. 哈希**不等** → 判定 **drift**（见下）；
3. 台账中**不存在对应的门禁记录行** → **按 drift 处理**（"没有基准可比对"不等于"上游可信"）。

比对的对象是**哈希字符串**：不做内容比对、不做时间戳比对、不引入人工判断。

### reconcile 基准哈希（`baseline-hash`）：覆盖集 / 算法 / 记录 / 责任 / 时机

| 项 | 规定 |
|----|------|
| **覆盖集** | 每个 `gate fatal` 门禁的「被审产物集」；基准哈希是该集合的**单一聚合内容哈希**。集合成员一律以**文件内容**为单位 |
| **算法** | 见下方「算法（可按文复算）」 |
| **记录位置** | 台账（workpad）的「门禁记录」行 `baseline-hash` 列 |
| **写入者** | **主 Agent 独占**（裁判专家只在报告中给出"被审产物集清单 + 结论"，**不写台账**） |
| **时机** | 收到该 `gate fatal` 门禁 `pass` 结论之后、勾选该阶段 exit criteria 之前 |
| **缺失后果** | 未写入基准哈希 ⇒ 该门禁**不成立**；「写入基准哈希」必须出现在对应阶段的 exit criteria 中。**同理**：`结论 = pass` 时未写入 `verified = true` ⇒ 该门禁**不成立**（独立验证位缺失 ⇒ 该行无效） |

**禁用的取哈希方式**：任何依赖版本控制命令的取法（**不得依赖 `git`**）；不得做模糊匹配；不得以时间戳作回退基准。

**算法（可按文复算；规则层内的唯一定义点 = 本节，溯源见本 change 的设计说明 §4.2）**

规范化 `norm(f)`（对每个成员文件）：

1. 去除 UTF-8 BOM；
2. 行尾 `CRLF` / `CR` 统一为 `LF`；
3. 删除每行行尾的空白字符（空格与 Tab）；
4. 文件末尾多余空行压缩为单个 `LF`；
5. 空文件视为空串。

哈希与聚合：

- 单文件：`h(f) = sha256(norm(f))`，取十六进制小写**全 64 位**（仅用于聚合，**不写入台账**）；
- 聚合：`baseline = sha256(join_{f ∈ sort_by_path(集合)}( path(f) + "\n" + h(f) + "\n" ))`，取十六进制小写**前 12 位**写入台账；
- 比较 = 写入台账的 **12 位**字符串相等。

**集合不完整**：被审产物集**为空**、或任一成员缺失 ⇒ 该门禁**不得通过**（由 preflight 拦截）。

### drift 的后果与路由（固定五步，无判断空间）

1. **不派发**本阶段；
2. 该门禁及其**全部下游门禁**结论级联标记为**作废**；
3. **判定返工模式**（`微调回流` / `推倒重来`；判定权四级见 [`AGENTS.md`](AGENTS.md) 的 Routing Rules 段）；
4. **退回**产出该被审产物集的阶段，经本协议重新进入；
5. 重过门禁 → 写入**新的**基准哈希 → 才允许重新向下游派发。

台账之外的任何产物（规约、契约、报告、诊断单）都不得成为"实际状态"的载体：**状态只存在于台账**（单一权威状态）。

### blocked 出口（一等状态，与 pass / return 互斥）

- `blocked` **不是**失败重试、**不是**返工、**不是**降级放行；
- 进入 blocked 的专家必须产出**三段式 brief**：① **缺什么**（具体到密钥名 / 权限 / 决策项）② **为什么它阻塞验收**（指出哪条 exit criteria 因此无法判定）③ **需要人做什么具体动作**（形状见 `.superpowers/sdd/task-brief-template.md`）；
- 流水线**停在当前阶段**等待人类输入：不自动重试、不自动延长超时、不跳过；
- **禁止条款**：若某阶段能在**显式记录假设**的前提下继续推进，则**禁止**声明 `blocked` —— `blocked` 只用于"不解决就无法判定验收"的情形；
- `blocked` 状态**不计入** phase timeout。
- **人机步骤挂载（`wizard`）**：当 ③ 需要人类在第三方控制台 / 密钥 / CI secrets / 一次性迁移中逐步操作时，主 Agent **应**调用 `wizard` 生成可执行 bash 向导（基于技能内 `template.sh`），把「需要人做什么」从散文变成可跑脚本；向导默认落临时或 `scripts/` 路径，**仅当用户要求可重复安装路径时才入库**。Agent 自己能做的步骤**禁止**塞进 wizard。

### 派发（③）与 attempt 注入

**派发载荷清单（唯一定义点 = 本节；其余位置一律以链接引用，不得复述）**。派发 subagent 时必须携带：

1. **专家定义集** —— 被派发专家的定义（含其边界段）；
2. **简报模板** —— 派发简报的实例（**其形状与必含字段的权威落点 = 台账模板 / 简报模板的既有定义，本节不复述**）。**直接输入的"任务"由本项承载，不单列为条目**；
3. **技能库** —— 本阶段引用的技能目录名（以目录名表达，存在性由 preflight 核对）；
4. **契约** —— 含被派发的 ticket（含该 ticket 的 `执行者` 与 `attempt`）；
5. **上游产物** —— 取值为**本阶段上游产物集的成员**（以资产角色名为单位）。
   > **为什么必须有这一条**：每个阶段的 subagent 都必须读上游产物才能产出（Phase 1 协同者读规约集草稿、Phase 2 读规约集与契约、Phase 3 读契约与验收样本集、Phase 4 读实现产物集、Phase 5 读已通过的变更）。**preflight 只校验上游产物「存在」，而本清单此前未规定「交付」** ⇒ 该缺口使 subagent 拿不到输入而清单看起来完整。

> **条目形态纪律**：清单的每个条目必须可解析为**资产角色名**或**契约实体**；既非资产角色名、也非契约实体的条目 ⇒ **幽灵引用**，不得出现在清单中（"被强制携带却在任何位置都无定义"即为该类缺陷）。

- `attempt = 1` = **首次 kickoff**；
- `attempt > 1` 且返工模式为 **`微调回流`** ⇒ **续做**：prompt 必须显式写"**从当前状态续做，不要重做已完成的调查**"；
- 返工模式为 **`推倒重来`** ⇒ `attempt` 归 **1**，**重新 kickoff**（废弃旧产物，已完成的调查不复用）。

**attempt 计数语义**：`微调回流` 递增（n → n+1）；`推倒重来` 归 1。注入 prompt 必须与 attempt 对应的模式语义一致。

### 阶段出口（⑤）：门禁裁决与写入基准哈希

阶段出口按固定顺序执行：

1. **门禁裁决**：裁判专家给出结论（`pass` / `return`（必须附**返工模式**）/ `blocked`）；
2. **写入基准哈希**：收到 `pass` 后由**主 Agent** 写入台账「门禁记录」行（`baseline-hash` + `mode` + `attempt`）；**同时写入独立验证位列 `verified`**（**裁判判定**；`pass` 时须为 `true`）；
3. **勾选 exit criteria** → 经本协议进入下一阶段。

**缺基准哈希 ⇒ 该门禁不成立**（下游 reconcile 会按 drift 处理）。

### 台账纪律（进入阶段时执行）

**① 单一持久 workpad（三条例律，无例外）**

1. 一个 change **恰好一份** workpad（台账），且只**编辑**不**新建**；
2. **禁止另发总结文件**（"总结 / 汇报 / 进展"类文件一律不得新建）—— 任何阶段性总结都写回同一份 workpad。理由：一旦分叉，reconcile 就没有稳定载体可比（"哪个文件说了门禁结论"重新变成不可判定问题）；
3. change 的运行状态**只存在于该 workpad**（单一权威状态）—— 规约、契约、报告、诊断单一律不得成为"实际状态"的载体；它们都是**产物**。

**② 开工前先 reconcile 台账（三步固定）**

与"上游产物 drift 检测"是**两件不同的事**，不可互相替代：

1. **勾掉已完成**条目；
2. **修正计划**（含"哪些 ticket 的验收标准已不成立"）；
3. **确认验收标准仍然成立**。

**②bis 时序判据不依赖文件时间戳（显式声明）**

台账的时序判据取**墙钟单调不减**（新增行的时间戳不得小于前行），**不以文件系统时间戳（`mtime`）为判据**。

> **本条是对一处既存张力的显式化**：规约中曾把"台账落盘时间"操作化为"末次修改时间"；而已有实证表明 **`mtime` 不可靠**（某次变更中 `design.md` 的 `mtime` 早于其修复轮的写入）。既有实现已采用墙钟单调性 —— **其效果等价于解决该张力，但从未被声明、也从未被验证**。本条使其可见。**旧括注须被改写或标注为已被本结论取代**（见规约集），不得与新声明无关联地并存 ⇒ 否则两处对同一判据给出不等价要求。

**③bis 删除 / 改名必须申报**

被审产物集成员的**删除 / 改名**必须记入台账的 `### 申报（删除 / 改名）` 段（成员 + 动作 + 理由 + 时间戳）；**未申报 ⇒ 校验器 `completion` 子命令判 `FAIL`**（等价 `drift`，依 `completion-verification` R3/R5）。

**③ 临时性验证改动必须记录并回滚**

为验证而做的临时改动（临时日志、临时开关、临时文件）**必须随做随记**在台账："做了什么 / 何时 / 是否已回滚"；**回滚必须发生在阶段退出之前** —— 未回滚的临时改动视为遗留污染，不得进入该阶段的出口门禁。

> **台账的形状**（环境戳固定一行 / `target` / `change` / 门禁记录表 / 进度条目 / `Confusions` 段）由**台账模板** `.superpowers/sdd/progress.md` 固定；写入权分工（门禁记录行仅主 Agent；进度与 `Confusions` 由派发中的专家，限自身 ticket 区段）见 [`AGENTS.md`](AGENTS.md)。

---


<!-- source: WORKFLOW.md :: 工具取证卫生（Shell / 脚本触发前） (core) -->
## 工具取证卫生（Shell / 脚本触发前）

> **决策**（硬约束 / 不新增门禁）见 [`AGENTS.md`](AGENTS.md)「工具取证卫生（硬约束）」；本节只写**操作**。跨阶段常驻（非仅 Phase 3）；经 core 规则包每阶段注入。

**触发**：准备调用 Shell，或执行仓库/约定脚本（含 `verify.py`、`sdd-verify.sh`、`flow_gate`、安装/同步脚本等）**之前**，必须先过下列检查。

1. **够用即停** — 若 `Read` / `Grep` / `Glob`（或等价只读工具）**已经**能回答当前问题，**禁止**再为「溯源确认」「再看一眼」开 `ls`、`git remote`、目录遍历类 Shell。直接基于已有证据答复或继续下一决策。
2. **溯源按需** — 仅当用户或契约**明确**要求仓库来源、remote、安装路径、版本命令时，才允许 git/shell 溯源。
3. **文件事实优先非 Shell** — 查 skill、规则、配置、源文件内容时，默认 `Read` / `Glob` / `Grep`；**不要**把 Shell 当默认文件系统工具。
4. **Aborted 规避** — Shell 若报 `failed to spawn` / `Aborted`：
   - **禁止**空等、禁止连环重试同一长命令；
   - 改走非 Shell 路径（只读工具），或**至多**用短命令重试 **一次**；
   - 仍失败 → 向用户/台账标明「Cursor 工具启动失败」，并基于**已有证据**继续；**禁止**假装命令已成功或把空转写成证据。
5. **与 Pass-state 的关系** — 本条**不削弱**「`done` / AC 前须有命令+输出」；只禁止**无信息增益**的多余 Shell。契约/门禁要求的 verify 仍必须跑，且输出须入台账。

**自检（开 Shell 前问一句）**：这次调用会不会带来当前问题尚未掌握的、可行动的新事实？若否 → 不开。

---


<!-- source: WORKFLOW.md :: 门禁质量（preflight 校验、门禁清单与超时预算） (core) -->
## 门禁质量（preflight 校验、门禁清单与超时预算）

### preflight：阶段启动前的机械校验（**本节为唯一定义点**）

每个阶段启动前，协议必须校验**三件事**：

1. **技能存在性**：配置清单为**本阶段**引用的技能名，在技能库中存在对应的技能目录；
2. **专家存在性**：本阶段路由到的专家名，在专家定义集中存在；
3. **上游产物存在性**：本阶段的上游产物集**存在且非空**（产物集定义见本文「阶段进入协议」的被审产物集）。

任一不过 ⇒ **拦截并停在当前阶段**：不崩溃、不跳过、不硬着头皮上、不"先跑起来再说"。拦截后的正确动作是**报告并停下**（可转 `blocked`），**不是**自动修正。

preflight 只做**存在性核对**，不做语义判断（"技能质量好不好"不是 preflight 的问题）。

### 门禁清单（分级引用 + 被审产物集 + 超时预算）

**分级判定**（谁该 fatal）属决策，权威落点 = [`AGENTS.md`](AGENTS.md)；下表是本文件的**操作侧**内容（超时预算 + 被审产物集），机器可读字段见 `openspec/config.yaml` 的 `gates:` 段。同一事实不得有两个不同值。

| gate-id | 阶段 | 被审产物集（基准哈希覆盖范围） | phase timeout | per-ticket timeout |
|---------|------|-------------------------------|---------------|--------------------|
| G0 | Phase 0 出口 | 领域模板 + 本次新增/修改决策记录 + 对齐记录 + 澄清工作纸（clarify）+ 假设台账 + 未决问题台账 | 45 min | — |
| G2 | Phase 2 质检 | 规约集 + 契约 + 设计说明 + 验收样本集 + 等价类/组合清单 + 缺口攻击清单 + 人读摘要（human-brief）+ 构成深度表（constituent-depth）+ 选型矩阵 + 架构说明 + 测试策略 + REQ 追溯（requirement-trace） | 30 min | — |
| G3 | Phase 3 出口 | 规约集 + 契约 + 实现产物集（= 契约落地清单去重）+ **证据角色目录**（`evidence/**`）；**不含**整份台账 workpad（台账仍记门禁结论，但不进哈希覆盖集） | 180 min | 30 min（**可按 ticket 覆盖**） |
| G4 | Phase 4 审查 | 实现产物集 + 规约集 | 60 min | — |
| G5 | Phase 5 归档 | 归档目录内容清单 + 同步结果 | 20 min | — |
| GA | 架构体检（独立流程） | 体检报告 | 无硬超时（仅记录） | — |
| GB | 台账 `Confusions` 内容质量 | 台账 `Confusions` 段 | 无硬超时（仅记录） | — |
| GC | 新术语入词汇表 | 规约集 + 契约 + 词汇表 | 无硬超时（仅记录） | — |

- **Phase 1 不单设门禁**：其验收由 G2（Phase 2 质检）承担。Phase 1 只有**阶段预算** 60 min —— 阶段预算**不是**门禁条目，不得写成门禁。理由：门禁必须同时给出被审产物集，而 Phase 1 的产物正是 G2 的被审对象；单设一个无产物集的门禁会与"空产物集 ⇒ 门禁不得通过"直接冲突。
- **不存在"空被审产物集"的门禁条目**：被审产物集**为空**、或任一成员缺失 ⇒ 该门禁**不得通过**（由 preflight 拦截）。
- **超时语义 = 报告并停下**（可转 `blocked`）；**禁止**自动重试、**禁止**自动延长、**禁止**自动降级放行。
- `blocked` 状态**不计入** phase timeout（等待人类输入不属于挂起）。
- 独立流程（架构体检）为 advisory，声明"无硬超时"（仅记录）。

### per-ticket 超时预算的覆盖规则

- 默认值 **30 min** 为**下限**；宽粒度 ticket（跨多文件 / 多类规则）可声明更高的预算（建议 60–90 min）。
- **覆盖值必须有声明位置**：写在**执行契约的 implementation notes** 中（形如"**per-ticket 超时预算声明**：90 min"）；**不得隐式放宽**。
- 逐 ticket 推进的阶段（Phase 3）同时受 **phase timeout（180 min）** 与 **per-ticket timeout（默认 30 min / 可覆盖）** 两级约束。
- 设计期默认值可由用户或主 Agent 调整；调整须在**同一 change 内回写本节与 `openspec/config.yaml` 的 `gates:` 段**（同一事实不得有两个不同值）。

### 核对入口：可复跑校验器（`scripts/verify.py`）

上文的机械核对项由仓库内脚本提供。**证据形态纪律**（为什么必须用脚本）的权威落点 = [`AGENTS.md`](AGENTS.md)「证据形态（可复跑优先）」节；本节只给**运行方式与覆盖范围**。

> **汇总三态**：干净克隆 / 无活动 change 时，业务段打印 `NOT EVALUATED` 并退出 **2** —— 这是**预期行为**，不是回归；CI 必须把 2 视为**未放行**。有活动 change 且全过 ⇒ 两组 `pass`，退出 0；任一失败 ⇒ 退出 1（FAIL 优先于未评估）。**单检查子命令**只聚合实际产生检查行的那一段：检查 PASS ⇒ 退出 0；检查 SKIP ⇒ 该段未评估 ⇒ 退出 2。

| 命令 | 覆盖的判据 |
|------|-----------|
| `python3 scripts/verify.py all` | 下列全部；汇总分列 `PASS=`/`FAIL=`/`SKIP=`（SKIP 不计通过）；同次打印「OpenSpec 产物齐全」与「业务门禁通过」，按分组三态给标签（`pass` / `fail` / `NOT EVALUATED`）；退出码 **0 = 两组 pass / 1 = 任一 FAIL / 2 = 无 FAIL 但至少一组未评估**；可选 `--change NAME` 只扫该活动 change |
| `python3 scripts/verify.py archive` | 显式校验归档 change（需 `--change NAME`）：G0/G2/G3/G4/G5 台账行与归档产物复算、G4 合法 N/A；**不进入 `all` 默认扫描** |
| `python3 scripts/verify.py revision` | `revision` 复算 + 两份运行时副本的派生标记比对（**缺基准哈希即门禁不成立**的证据） |
| `python3 scripts/verify.py copies` | 两份运行时副本**逐字节一致** |
| `python3 scripts/verify.py skills` | 技能库 vs `scripts/baselines/skills.sha256` 基线（**技能库字节级未改动**的跨 change 证据） |
| `python3 scripts/verify.py experts` | 专家边界段不变量（并报告**措辞变体**，使漂移可见） |
| `python3 scripts/verify.py delivery-chain` | 交付链：需求拆解模板 / 契约条件强制 / 联调槽 / 三新专家 / 清单计数 |
| `python3 scripts/verify.py closed-loop` | 业务闭环：活动 change 的 hop 证据表形状（WIRED/BROKEN/N/A；未处理 BROKEN ⇒ FAIL） |
| `python3 scripts/verify.py refactor-log` | TDD 可读性：companion 存在性 + 规则层 RGR 覆盖句 + 台账「Refactor 收口」行形状（空自述/缺行 ⇒ FAIL） |
| `python3 scripts/verify.py human-brief` | 人读层：模板扫读节 + 活动 change 的 `human-brief.md` 必填节形状（缺节/空节 ⇒ FAIL） |
| `python3 scripts/verify.py constituent-depth` | 构成深度：模板 + 词汇表术语 + 活动 change 表/合法整表 N/A / 种子层 / deep 映射 / shallow upgrade / deep 证据占位拒绝 |
| `python3 scripts/verify.py business-landing` | 业务落地主路径：拆解映射表/主路径 N/A、design 机制支撑节、两候选或 N/A、条件架构探深痕迹；与构成深度正交 |
| `python3 scripts/verify.py pinned-skills` | 固定斜杠：`/sdd` 等源文件 + Agent 技能根挂载（gstack 式） |
| `python3 scripts/verify.py skill-count` | 技能计数允许清单法 |
| `python3 scripts/verify.py specs` | 规约的 Validation Matrix / DoD / R↔V 覆盖 / 无路径无代码片段 |
| `python3 scripts/verify.py workpad` | 台账核对：字段齐备 / 基准哈希复算（drift）/ `mode` 与结论一致 / `attempt` 语义 / 时间戳单调不减 |
| `python3 scripts/verify.py reports` | 报告形状核对：头部字段 / 结论取值域 / 返工模式必填 / 被审产物集非空 |
| `python3 scripts/verify.py scope` | 范围闭包：源条目清单 ↔ 范围表（双向差集）/ 叶子粒度 / 交付落点 / 推迟升级 / 原理上限登记 |
| `python3 scripts/verify.py architecture` | 架构决策形状：候选方案 / QAS 可执行检查 / W0 / ADR 扩展字段 |
| `python3 scripts/verify.py guard` | 执行护栏：WIP=1 / 契约字段 / W0 L3 / context manifest |
| `python3 scripts/verify.py metrics` | 台账派生聚合：耗时 / attempt / 门禁失败 / findings |
| `python3 scripts/verify.py commands` | 命令表完整性：校验器的子命令集合 ↔ 本表行集合（双向差集） |
| `python3 scripts/verify.py selftest` | **量具自证**：好样本必过、坏样本必被抓 |
| `python3 scripts/verify.py test-quality` | 极端场景测试接线：词汇表 3 条新术语 / Phase 2 清单两项 / Phase 3 出口两项（依据 `test-quality`） |
| `python3 scripts/verify.py acceptance-coverage` | 验收完备度接线：对抗者专家 / 四 fatal+两 advisory 关键词 / 模板 / 活库示范 / 词汇表术语 |
| `python3 scripts/verify.py completion` | 完整性对账：活动 change 的必需产物集 ↔ 申报段（缺失且未申报 ⇒ FAIL） |
| `python3 scripts/verify.py dispatch` | Command 式派发：台账下一跳 Command 形状 + `row-id` ∈ 配置清单 `dispatch_table`（不做漏派语义机判） |
| `python3 scripts/verify.py clarify` | 覆盖网格 10 维 / 适用性列 / Missing 处置 / 问题卡 / 假设 / 决策账本 / DoR（含需求画像已定、REQ 条目已编号） |
| `python3 scripts/verify.py assumptions` | 假设表 8 列 / 状态域 / open 有 owner 与到期 |
| `python3 scripts/verify.py selection` | 选型标准/候选/加权复算/敏感性/Kill/Spike/ADR |
| `python3 scripts/verify.py coverage` | 覆盖矩阵 7 列 / 高风险负样本（由需求画像/优先级派生）/ 证据非占位 |
| `python3 scripts/verify.py intake` | 需求画像字段与枚举 / REQ 条目 / 类型·变更面驱动必答维度（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py trace` | REQ 追溯全覆盖 / G2 设计·任务·AS / G3 测试·证据 / 无孤儿 AS（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py architecture-fitness` | 架构适应度：高优 QAS 命令+阈值 / Seam CodeGraph|兜底输出 / ADR 可解析+Consequences|Revisit（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py test-evidence` | 测试执行证据：test-results 汇总必填；coverage passing↔测试 ID；G3 下 P0 不得全 planned；gap 须 owner+处置（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py quality-metrics` | 质量度量：lint/复杂度/重复率/公共 API 文档/依赖安全固定行；命令+频率+结果或 N/A:理由（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py ambiguity-scan` | 歧义扫描 / 示例映射 / 问题召回双统计：适用性、行数与类数、WHEN/THEN、处置非空、§7 两计数（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py implement-trace` | 实现票三动作：改前读路径 / 改中真实入口 / 改后可用可读；逐票非空；codegraph|N/A、path:line|N/A、红+正常/失败、漏掉/新增+维护任务（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py selection-order` | 选型顺序四步闸：§0 ①–④ 齐备；退出条件非空；③ 未触发须理由、触发须含「改变」；候选含本地基线；Spike 未验证 ⇒ Kill 非空（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py fault-derivation` | 故障推导：`test-strategy` §4′ 七信号逐行（触发证据或未触发+理由）/ 可观察断言 / 合法层次 / AS-id；§4″ 反向验证结论须为「抓住」；反 flaky 禁语（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py decision` | 决策门禁接线：矩阵类型数 / P0 宿主适配器与能力等级 / 活动 change 决策证据与待决策；只核形状与接线，真实宿主 UI 与人工响应须另附证据（默认 advisory；`--strict` 升 FAIL） |

| `python3 scripts/verify.py project-discovery` | 项目画像：存在/可解析/有 build 或语言证据/指纹新鲜；缺失 SKIP，伪造或过期 FAIL（不冒充已探索） |
| `python3 scripts/verify.py requirement-ledger` | 需求台账：opt-in change 的基线已确认真实、哈希未漂移、无阻塞问题/对抗项；缺失或篡改 FAIL |
| `python3 scripts/verify.py index-freshness` | 索引新鲜度：`.codegraph/lifecycle.json` 指纹与当前工作区一致；缺失 SKIP，过期 FAIL |
| `python3 scripts/verify.py reuse-first` | 复用优先：`evidence/reuse-analysis.json` 实际检索 ≥2、decision 合法、NEW 有理由；缺失 SKIP |
| `python3 scripts/verify.py architecture-consistency` | 架构一致性：`.openspec/architecture-profile.json` 存在且无领域→基础设施违规依赖；缺失 SKIP |
| `python3 scripts/verify.py standards` | standards/java.md §1–10 + checklist ≥7 行 |
| `python3 scripts/verify.py presence` | 阶段产物存在性：按 status 要求 clarify/assumptions/selection/coverage；N/A 须显式 |
| `python3 scripts/verify.py record-skills` | 有意同步上游技能库后，**重录基线** |

### Command 式动态派发（操作）

> 决策语义权威 = [`AGENTS.md`](AGENTS.md)「Command 式动态派发」；机器可读行 = 配置清单 `dispatch_table`。

在阶段内需要支援角色，或门禁/联调/缺陷触发跨阶段回流时，主 Agent **必须**：

1. 用当前事件/状态键匹配 `dispatch_table`（只读配置清单行，不凭记忆另造专家）；
2. 多命中 → 取 **priority 最小** 的一行作为生效 Command；其余命中写入台账「待派 / 并行轨道」；
3. 在 workpad 写入「下一跳 Command」表行：`row-id` / `expert` / `event`；
4. 经阶段进入协议（若跨阶段）后 **串行** 派发该专家；WIP=1；
5. 跑 `python3 scripts/verify.py dispatch` 核对形状（有 Command 记录时）。

独立流程（wayfinder / triage / 架构体检）**不**走本表。阶段主责仍按 Routing Rules 静态表。

- **不变量清单**放在 `scripts/invariants.json`。⚠️ 它**只承载已落成的措辞**，不定义"应该有哪些类"——类目的权威仍是 `doc-config-governance` R4 与 `gate-quality` AC8。改类目要改规约，改措辞才动该文件（**它不得成为第二定义点**）。
- **运行时副本路径**可用环境变量 `OPENSPEC_RUNTIME_COPIES` 覆盖（路径分隔符分隔）；副本不存在时该检查报 **`SKIP`** 而非失败 —— 模板被他人克隆时那些路径本就不存在。
- 脚本**只做存在性与形态核对，不做语义判断**（与 preflight 同一条原则）。

---


<!-- source: docs/glossary.md :: 状态机语义 (core) -->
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


<!-- source: docs/glossary.md :: 门禁质量 (core) -->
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

**G3 核验绑定（G3 核验绑定集）**:
Phase 3 出口（G3）基准哈希的**被审产物集**：规约集 + 契约 + 实现产物集（契约落地去重）+ 证据角色目录；**不含**整份台账。台账仍是单一权威状态与门禁记录落点，只是不进入该内容哈希覆盖集。机器可读成员落在配置清单；语义权威见 capability `verify-honesty`。
_Avoid_: 用「状态在台账」推导「哈希必须含台账」；以台账为唯一可复算成员冒充完整 G3 绑定；把进度追加当成验收内容变更

**change 作用域隔离**:
校验器在传入活动 change 名时，所有按活动 change 目录扫描的检查**只**读取该目录；不得因其它活动 change 的坏报告或缺失而误伤。未传名时仍扫描全部活动 change。
_Avoid_: 隐式把其它活动 change 当依赖扫入；「只过滤部分检查」冒充已隔离

**双结论出口**:
同一次校验器调用必须同时给出「OpenSpec 产物齐全」与「业务门禁通过」两段人读结论；每段按分组三态给标签；任一段 `fail` 或全局存在失败 ⇒ 进程退出码非 0。不新增 gate-id。
_Avoid_: 拆成两个独立子命令才给结论；把跳过当成任一段「通过」；用单段输出冒充双结论

**分组三态（group tri-state）**:
校验器汇总出口对每个分组给出的三种状态：`pass`（组内至少 1 个非跳过检查且 0 失败）/ `fail`（至少 1 失败）/ `not_evaluated`（0 个非跳过检查）。**FAIL 优先于未评估**；`PASS + SKIP` 仍为 `pass`。
_Avoid_: 把 SKIP 计入 pass；把空组当 pass；用 WARN 等第四种 per-check 状态替代

**NOT EVALUATED（分组未评估）**:
某分组没有任何适用检查（空组或全跳过）时的状态。**不是通过**，对外必须原样打印 `NOT EVALUATED`；无活动 change 时业务组即此态，`all` 退出码为 2。CI 必须把 2 视为未放行。意图评测沿用同一纪律：缺模型命令/端点、缺输出、缺独立评分或独立性证据时同样打印 `NOT EVALUATED`，不得用数据集完整性、样本 hash 或 runner 自测替代。
_Avoid_: 把 SKIP/空组当 pass；把「无对象可验」说成「业务门禁通过」；用退出 0 掩盖未评估；把 smoke test 当统计结论

**双向样本（good / bad）**:
判据自证的一对样本：**必过样本** `G-<验证项 ID>`（构造出一个**必须判通过**的实例）与**必失败样本** `B-<验证项 ID>`（构造出一个**必须判不通过**的实例）。
单侧样本只能证明判据"不是永远通过"，证明不了"不是永远不通过"；**判据二义 / 依赖外部状态 / 写法永假**这三类失效只有双向样本能暴露。
适用范围 = **本次 change 中新增或被修改**的验证项；既有验证项不追溯，但须显式登记（**触发条件 = 其下次被修改**）。
_Avoid_: 反例演练（那只是必失败的一侧）、测试用例（该词指向「验收样本」，不指本条目）、示例

**验收样本**:
把一个「通过判据」展开成的**具体输入与预期**（形如"给定 X，期望 Y"），由 Phase 1 的协同产出者编写，供实现阶段落成测试代码。
与「通过判据」的关系 = **实例化**（判据是一句话的真假条件，验收样本是它的一个具体实例）；与「双向样本」的关系 = **目的不同**（后者校准判据本身是否可分辨好坏，前者给实现者可直接落成测试代码的实例）。
每条判据至少一个正常路径样本与一个边界/异常路径样本；单侧不算满足。
_Avoid_: 测试计划、验收表、断言清单、双向样本（那是判据的校准，不是判据的实例化）


<!-- source: docs/glossary.md :: 工具取证卫生 (core) -->
## 工具取证卫生

> Agent 在调用 Shell / 约定脚本前的取证纪律；决策见 `AGENTS.md`，操作见 `WORKFLOW.md`。经 core 规则包常驻注入；**不**等于能 hook Cursor Shell 进程。

**工具取证卫生**:
够用即停、溯源按需、文件事实优先非 Shell、Aborted 规避的合称；触发于准备开 Shell 或跑仓库/约定脚本之前。
_Avoid_: 把空转 Shell 当已取证、声称已拦截 IDE 工具进程

**够用即停**:
`Read` / `Grep` / `Glob`（或等价只读工具）已能回答当前问题时，禁止再为「溯源确认」开 `ls` / `git remote` / 目录遍历类 Shell。
_Avoid_: 结论已有仍再开 Shell「再确认一下」

**溯源按需**:
仅当用户或契约明确要求来源、remote、安装路径、版本命令时，才允许 git/shell 溯源。
_Avoid_: 默认每次查文件都先 `git remote`

**Aborted 规避**:
Shell 报 `failed to spawn` / `Aborted` 时禁止空等与连环重试；改非 Shell 路径或至多短命令重试一次；仍失败则标明 Cursor 工具启动失败并基于已有证据继续。
_Avoid_: 连环重试同一长命令、把 Aborted 空转写成成功证据


<!-- source: templates/context-manifest.yaml (core) -->
# 阶段上下文清单模板（复制到目标项目或 change 的 `.superpowers/sdd/context-manifest.yaml` 后改写）

> 目的：让每个阶段只读必要产物、禁读不该看的中间推理，并使“评审者独立”可审计。
> 本清单是**输入声明**，不是状态载体；状态仍只在 workpad。

phases:
  "0":
    reads:
      - CONTEXT.md
      - docs/adr/
      - 现有代码的只读探索（按模块/目录收窄）
      - cross-capability-probe 技能
      - clarify.md
      - assumptions.md
      - open-questions.md
    forbidden:
      - 实现代码的修改
      - 其他 change 的执行契约
    writes:
      - CONTEXT.md
      - docs/adr/
      - 需求拆解（含跨能力业务交互）
      - clarify.md
      - assumptions.md
      - open-questions.md
    upstream: []
    budget_min: 45

  "1":
    reads:
      - CONTEXT.md
      - docs/adr/
      - Phase 0 质量属性场景清单
      - 目标仓 CodeGraph 索引与 explore 输出（只读；命中结构影响面触发时）
      - codegraph-impact 技能
    forbidden:
      - 实现代码的修改
      - 实现者的中间推理
    writes:
      - design.md
      - specs/
      - acceptance-samples.md
      - execution-contract.md
    upstream: ["0"]
    budget_min: 60

  "2":
    reads:
      - specs/
      - design.md
      - acceptance-samples.md
      - execution-contract.md
      - selection-matrix.md
      - architecture.md
      - test-strategy.md
    forbidden:
      - 实现代码
      - 实现者的中间推理
    writes:
      - qc-report.md
    upstream: ["1"]
    budget_min: 30

  "3":
    reads:
      - execution-contract.md
      - acceptance-samples.md
      - design.md
      - specs/
      - business-closed-loop-check 技能
      - 目标仓 CodeGraph（闭环 hop 取证时）
      - coverage-matrix.md
      - evidence/coverage-matrix.md
    forbidden:
      - 评审者的草稿
      - 其他 ticket 的未完成产物
    writes:
      - 实现文件与测试
      - workpad 进度条目
      - evidence/closed-loop.md（适用时）
    upstream: ["2"]
    budget_min: 180

  "4":
    reads:
      - 固定点与 HEAD 的 diff
      - specs/
      - design.md
      - docs/adr/
      - acceptance-samples.md
      - workpad 证据槽
      - standards/
      - review-checklist-java.md
    forbidden:
      - 实现者的中间推理
      - 其他审查轴的草稿
    writes:
      - review-report.md
    upstream: ["3"]
    budget_min: 60

  "5":
    reads:
      - review-report.md
      - specs/
      - workpad
      - 归档清单
    forbidden:
      - 改写已归档 spec 的语义
    writes:
      - 归档目录
      - 共享规约
      - workpad
    upstream: ["4"]
    budget_min: 20

# 使用规则
# - “禁读”是硬约束；无法遵守时必须在报告中显式声明降级，不得宣称独立。
# - Architecture & Risk 审查轴默认只读工具（Read/Grep/Glob），不读实现者的中间推理。
# - W0 / spike 使用独立 worktree；spike 代码可丢弃或带证据晋升。

# 专家级上下文治理（策略/权限/交接/预算/溯源）
# 机器可读权威 = templates/context-governance.json
# 策略：ARTIFACT_ONLY（跨专家默认）/ SESSION_RESUME（同专家重试）/ SELECTIVE_CONTEXT / FRESH_CONTEXT（Phase 2/4/独立评审）


<!-- source: AGENTS.md :: Pipeline Overview (phase 0) -->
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


<!-- source: AGENTS.md :: 访谈口径与提问质量（Phase 0） (phase 0) -->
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


<!-- source: AGENTS.md :: Routing Rules (phase 0) -->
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


<!-- source: WORKFLOW.md :: Phase 0: 对齐 (Alignment) (phase 0) -->
## Phase 0: 对齐 (Alignment)

**触发**: 新变更需求到达

**Agent**: `product-manager`（路由由 `agents-orchestrator` 完成）

**Skills**: `grill-with-docs` + `domain-modeling` + `cross-capability-probe`（需求拆解期间条件加载）

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段门禁 = `G0`（**分级判定**见 [`AGENTS.md`](AGENTS.md)；**超时预算**见本文「门禁质量」节）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）

### 执行步骤

```
① 加载 grill-with-docs skill
①′ **意图预检（Intent Preflight；产出 `clarify.md §0″ 意图理解卡`）** —— 决策语义见 [`AGENTS.md`](AGENTS.md)「意图预检与追踪」：
   ├─ 必填：业务结果 / 角色与流程 / 约束与非目标 / 已确认事实 / Agent 推断 / 待确认假设 /
   │   未决决策 / 风险（接口·数据·安全·权限·性能·并发·恢复）/ 验收与测试维度 / 风险档位+证据
   ├─ 来源分离：Agent 推断不得写成用户确认；推断附验证方式或转 A-id；高风险未知挂 Q-id 或 blocked
   ├─ 深度自适应：`light` 用精简卡；`standard` / `high` 必须补风险证据与测试维度
   ├─ 事实先查：仓库 / 文档 / 配置 / 测试 / CodeGraph；查不到再问用户
   └─ 机械核（advisory）：`python3 scripts/verify.py intake --change <name>`
② 一次一问，走遍决策树（**口径声明**见 [`AGENTS.md`](AGENTS.md) 的「访谈口径与提问质量」节 —— 本流水线对技能默认"整轮批量"模式的有意 opt-out）
   ├─ 事实从环境找（代码、文档、配置）
   ├─ 决策问用户（提供推荐答案；**不得自问自答** —— 那是 bug，须立即改问用户）
   └─ 若某决策 **ungrillable**（答案取决于实际观感 / 性能 / 交互体验，靠谈话无法收敛）
      → 停止纠缠：转 `prototype` 产出一次性原型，或走 `blocked` 索取实物证据
③ 用户用模糊术语
   ├─ domain-modeling 介入 → 精确定义
   └─ 立即写入 CONTEXT.md（不批量处理）
④ 遇到难回退决策 → 检查 3 条件：
   ① 回退成本高？② 不读上下文看不懂？③ 有真实权衡？
   都满足 → 创建 ADR
⑤ 用具体场景压力测试概念边界
⑤′ **跨能力业务交互探针**（加载 `cross-capability-probe`）
   ├─ 从业务点表抽出能力/系统集合
   ├─ 对每对能力一次一问：是否存在「A 发生 ⇒ B 必须做什么？」
   ├─ 有 → 写入需求拆解「跨能力业务交互」表（WHEN / THEN / 源能力 / 目标能力 / 失败策略）
   ├─ 无 → 勾选「无跨能力联动」并写理由，或写入 Non-Goals
   └─ **禁止**用接口清单行冒充 Policy；接口表管存在性，交互表管触发关系
⑤″ **歧义扫描与示例映射**（写入 `clarify.md` §2′ / §2″）
   ├─ 未知度 medium/high 或风险 high/critical ⇒ §2′ ≥4 行且覆盖 ≥2 类；否则 N/A + 理由
   ├─ 固定 8 类：术语 / 边界 / 例外 / 度量 / 角色 / 时序 / 所有权 / 失败语义
   ├─ 每行「变成例子」须 WHEN…THEN…，处置落到 Q-id / A-id / 接受
   ├─ 每个 P0 REQ 在 §2″ 至少 1 个用户可判定例子（禁「优雅处理」类）
   └─ G0 前填 §7 问题召回双统计（漏问 / 加戏；可写 0（已核对））
⑤‴ **分布式/并发场景推导**（写入 `test-strategy.md` §4‴）
   ├─ 触发：`risk-profile.md` 的 `concurrency-distributed` = 是，或需求出现消息/事件/异步/重试/幂等/多实例/网络分区/再均衡/故障恢复
   ├─ 逐场景 D1–D7：触发证据 / 应推导用例 / 可观察断言 / 层次 / 环境 / 绑定 AS-id
   ├─ 未触发 ⇒ `> N/A: <理由>`（须说明无触发路径）
   └─ 机械核（advisory）：`python3 scripts/verify.py fault-derivation --change <name>`
⑥ 用户确认 shared understanding（**必须由用户给出**，agent 不得代答）
⑦ 标注每个决策的来源：**用户明确选择** / **用户接受推荐**（后者须显式标注，不标注即视为未决策）
```

### 产出
- `CONTEXT.md` — 领域术语表（更新）
- `docs/adr/` — 架构决策记录（按需）
- `clarify.md §0″ 意图理解卡` — 业务结果 / 角色与流程 / 约束与非目标 / 事实·推断·假设分离 / 未决决策 / 风险 / 验收与测试维度 / 风险档位+证据（轻量精简；标准/高风险加深）
- `requirement-trace.md` 的 `## 0. 意图 → 需求映射` — `INT-* ↔ REQ-*`（与设计/任务/测试/证据链同文件）
- **需求拆解**（含强制「跨能力业务交互」表，或合法「无跨能力联动」声明）
- **需求对抗清单**（≥5：隐含假设 / 边界 / 可测验收 / 歧义 / NFR；**建议含**「是否存在两能力并列却无 WHEN→THEN？」）及处置 — 可写入 proposal §7 或 workpad
- **确认**: 用户确认已达成共同理解

### 需求对抗出口（编码前 · 来源 change `sdd-spec-acceleration`）

结构化需求形成后、进入 `/opsx-propose` 前：

1. 产出至少 5 条对抗问题并记录处置（改需求 / 接受假设 / 入 Non-Goals）
2. 人工确认清单已审
3. **未完成 ⇒ 不得宣称 G0 对齐结束、不得进入 Phase 1**

### Scratch → Promote（设计细化）

- HITL 设计确认前，允许在 `.superpowers/scratch/<change>/` 或独立 worktree 细化 design/AS 草稿
- 人工 `APPROVED`（或 `ACCEPT_WITH_RISKS` + 风险入台账）后，再写入 `openspec/changes/<name>/`
- **禁止**半截草稿长期占用 `openspec/changes/` 却未过设计确认

### HITL 载荷（仅认以下枚举）

| 载荷 | 含义 |
|------|------|
| `APPROVED` | 放行 |
| `REVISE` + 修订文档 | 打回并替换产物 |
| `ACCEPT_WITH_RISKS` + 风险表 | 显式带债放行；风险 MUST 写入 workpad「已知风险」 |
| `BLOCKED` + 三段 brief | 停在本阶段等人 |

**禁止** Agent 因返工次数达上限而**静默放行**。

### 自检清单（**advisory**：必须执行并记录结论，不阻断）

- [ ] 每个已敲定决策都标注了来源：**用户明确选择** / **用户接受推荐**
- [ ] 若「接受推荐」占比为 100%，已提示用户确认这是其判断而非默认，并记录其答复
- [ ] 命中的 ungrillable 项已**转出**（`prototype` 或 `blocked`），未在 Phase 0 反复硬聊
- [ ] 未出现 agent 自问自答（若出现 → 视为 bug，须改问用户后重跑本项）
- [ ] 若会话已明显过长 / 提问质量下降 ⇒ 已**拆分范围**或转 `prototype`（不得设问题数量上限）
- [ ] 需求对抗清单 ≥5 且已人工确认
- [ ] **能力补全 · clarify / assumptions（fatal）**：活动 change **须**产出 `clarify.md` / `assumptions.md`；运行 `python3 scripts/verify.py clarify` 与 `assumptions`，结论须 **PASS**；**FAIL ⇒ 阻断 G0 / 不得进 Phase 1**。`presence` 在 `all` 中；缺 clarify/assumptions ⇒ FAIL，不再 SKIP 绕过。依据 `capability-completeness` R1/R2/R7。
- [ ] **意图自适应摄入 · intake（advisory）**：运行 `python3 scripts/verify.py intake`（可选 `--strict`）；核对需求画像、REQ 条目与类型/变更面驱动必答维度。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `intent-adaptive-intake`。
- [ ] **意图理解卡 · intent preflight（advisory 形状）**：`clarify.md §0″` 的 13 项齐备；Agent 推断未写成用户确认；未决决策挂 Q/OQ/A/N/A；高风险未知有证据或阻断；`INT-*` 映射到 REQ。运行 `python3 scripts/verify.py intake` 与 `trace`，记录结论。依据本文件「意图预检与追踪」。
- [ ] **分布式场景推导（advisory）**：`risk-profile.md` 的 `concurrency-distributed=是` 时，`test-strategy.md §4‴` D1–D7 已逐场景推导且断言可观察；运行 `python3 scripts/verify.py fault-derivation`，记录结论。
- [ ] **歧义扫描与示例映射 · ambiguity-scan（advisory）**：运行 `python3 scripts/verify.py ambiguity-scan`（可选 `--strict`）；核对 §2′/§2″ 适用性与例子形状、§7 漏问/加戏双计数。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `requirement-ambiguity-mapping`。
- [ ] **架构适应度 · architecture-fitness（advisory）**：运行 `python3 scripts/verify.py architecture-fitness`（可选 `--strict`）；核对高优 QAS 命令+阈值、Seam 影响面证据、ADR 一致性。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `architecture-fitness-gates`。

> **分级说明**：上表除「能力补全 · clarify / assumptions」为 **fatal** 外，其余自检项为 **advisory**（必须执行并记录结论，但**不判不通过**）。假共识类主观项不得设成 fatal（不可复算）；能力补全形状可由校验器复跑，故升 fatal。

### 边界（完整版见 `.opencode/agents/product-manager.md`）
- ✅ 需求访谈、术语定义、**需求拆解**（多模需求源 A/B/C）
- ❌ 不写 spec、不做技术设计、不碰代码；用户未确认不得进入 Phase 1；无需求拆解成文不得进入 Phase 1

### 进入下一阶段条件
- [ ] **需求拆解**文档已产出（业务点、**跨能力业务交互**表或合法「无跨能力联动」声明、接口清单、约束、风险）且声明本轮**需求源模式**
- [ ] **意图理解卡已产出**：`clarify.md §0″` 13 项非空（或「无（已核对：证据）」）；每个 `INT-*` 映射到 REQ，每个 REQ 回溯 `INT-*` 或 `N/A: 理由`
- [ ] **风险证据成立**：`high` / `critical` 的风险行有证据；未知项挂 Q/OQ/A/blocked；`concurrency-distributed=是` 时 `test-strategy.md §4‴` 已填
- [ ] 跨能力交互形状成立：交互表 ≥1 行 **或** 已勾选「无跨能力联动」并含理由（多能力却两者皆无 ⇒ **不得**进 Phase 1）
- [ ] CONTEXT.md 已更新
- [ ] ADR 已记录（如需）
- [ ] 用户确认（**必须由用户给出**，agent 不得代答；且已按本阶段 advisory 自检清单核对「接受推荐」占比并记录结论）
- [ ] **写入基准哈希**（门禁 G0：被审产物集 = 变更清单 + 提案 + 领域模板 + 本次新增决策记录；由**主 Agent** 写入台账「门禁记录」行）—— **缺此项（基准哈希，以及 `pass` 时的 `verified = true`）即该门禁不成立**

---

**人工决策前置（适用时）**：本 change 若声明了 `applicable_types`（见 `.flow/decision-gate.json`），进入 Phase 1 前运行 `python3 scripts/decision_ctl.py status --change-dir <dir>` 与 `python3 scripts/verify.py decision`，把 pending/缺决策与结论写入台账；不要在未获批的范围/验收标准上继续设计。


<!-- source: templates/requirements-decomposition.md (phase 0) -->
# 需求拆解文档: <change-name>

**需求源模式**: A（仓库路径：…） / B（会话归档：`prd-input.md`） / C（外部系统：…） — 可组合；须显式声明本轮采用项  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/adr/` +（若有）`docs/architecture/` + …

> Phase 0 出口强制产物。缺本文件（或等价成文拆解）不得进入 Phase 1。

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | … | … | P0 |

## 2. 跨能力业务交互（强制）

> 管 **业务触发关系**（WHEN → THEN / Policy 链），不是接口存在性。  
> 「接口清单」不得冒充本表。WHEN/THEN 用领域语言，**禁止**写文件路径或代码片段。  
> 若本 change 业务点涉及 ≥2 个能力/系统，本表不得为空，除非勾选「无跨能力联动」并写理由。

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注（含 REQ ID） |
|----|---------------------|------------------|--------|----------|----------|--------------------------|
| IX1 | … | … | … | … | … | REQ-1；… |

- [ ] 无跨能力联动（仅当业务点 ≤1 个能力，或已确认彼此无触发关系）—— 理由：…

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| … | … | … | … |

## 4. 业务约束

- …

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| … | … | … |

## 6. Non-Goals（可选）

- …

## 7. 业务落地映射（强制 · 与构成深度表正交）

> **业务落地主路径**：业务结果 → 方案机制 → 可证伪验收（VM/样本 ID）。  
> **禁止**用构成深度表（deep/shallow）冒充本表已完成。  
> 仅当无新可执行行为/产物语义时，可勾选主路径 N/A。

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A  
- **理由**：<…>  
- **触发条件**：下次引入可执行行为/新产物语义时强制填映射表  

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|------------|
| BL1 | … | … | … |

## 8. 必填澄清维度（Phase 0）

> 与 clarify 覆盖网格互补；下列维度在拆解出口须有结论或显式 N/A。

| 维度 | 结论 / 处置 | 证据落点 |
|------|-------------|----------|
| 业务解释歧义（同一现象两种合理解释） | `<已扫描 / N/A:理由；指向 clarify §2′>` | clarify §2′ / §2″ |
| 意图理解（业务结果 / 事实·推断·假设 / 风险 / 验收与测试维度） | `<已填 / 精简卡 / N/A:理由>` | clarify §0″ / requirement-trace §0 |



<!-- source: templates/clarify.md (phase 0) -->
# Clarify: <change-name>

**Change**: `<change-name>`
**Owner**: `<role-or-person>`
**状态**: `<draft | in-progress | dor-ready>`

> Phase 0 澄清工作纸。先定需求画像与 REQ 条目，再按适用性深挖覆盖网格；假设与决策账本须可追溯到回答与来源。

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | `<greenfield/brownfield/migration/enhancement/bugfix/spike>` |
| 变更面 | `<UI/API/data/async/integration/auth/perf；可多选，逗号分隔>` |
| 风险等级 | `<low/medium/high/critical>` |
| 未知度 | `<low/medium/high>` |
| 必答维度 | `<覆盖网格维度名或编号，逗号分隔>` |
| 可 N/A 维度及理由 | `<维度: 理由；…>` |
| 本轮问题预算 | `<正整数>` |
| 停止条件 | `<何时停止追问 / escalate>` |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | `<谁在什么场景下使用>` | 用户 |
| 成功标准（可度量） | `<可观察、可度量的成功定义>` | 用户 |
| 非目标 | `<明确不做的范围>` | 用户 |
| 硬约束 | `<必须遵守的约束>` | 假设 |

## 0″. 意图理解卡（Intent Preflight · 轻量变更的最小记录）

> 目的：进入方案与实现前，把「用户真正要的业务结果」和「会影响正确性的未知」结构化。
>
> **来源纪律**：`来源/状态` ∈ {用户确认, 仓库事实, Agent 推断, 假设, 未知}。
> **状态映射**：已确认 = 用户确认 / 仓库事实 / validated / answered；已接受 = 接受推荐；待确认 = 假设 / open；阻断 = blocked；不适用 = N/A（须理由）。
> **Agent 推断不得写成用户确认**：推断必须附验证方式，或转成 `A-id` 假设 / `Q-id` 未决问题。
> **深度自适应**：
> - `light`：每行填内容，或写「无（已核对：<证据>）」；不强制填满 §2′ / §3 的全部深挖。
> - `standard` / `high`：风险行必须有证据；`high` 的未知项不得标「已确认」；命中高危信号时按风险流程升级或 `blocked`。
> **追问准入**：只问答案会改变业务行为、架构选型、风险等级或验收结果的问题；一次一个；仓库 / 文档 / 测试 / CodeGraph 能回答的先查；非阻塞细节记为有来源的假设。

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | `<用户真正要达成什么>` | 用户确认 | `<REQ-1 / A-1 / Q-1>` |
| 用户 / 角色 | `<谁在什么场景使用>` | `<用户确认/仓库事实/未知>` | `<来源>` |
| 核心流程与范围 | `<入口 → 主路径 → 出口；本轮范围>` | `<...>` | `<...>` |
| 明确约束 | `<必须遵守的技术 / 合规 / 时间约束>` | `<...>` | `<...>` |
| 非目标（不擅自扩展） | `<明确不做；无则写「无（已核对：<证据>）」>` | `<...>` | `<...>` |
| 已确认事实 | `<仓库 / 用户已确认的事实>` | 仓库事实 / 用户确认 | `<路径 / 命令 / 回答>` |
| Agent 推断（待验证） | `<推断及验证方式；不得当事实>` | Agent 推断 | `<验证命令 / A-id>` |
| 待确认假设 | `<A-id + 一句假设>` | 假设 | `assumptions.md` |
| 未决决策 | `<Q-id / OQ-id + 会改变什么>` | 未知 | `clarify §3 / open-questions.md` |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | `<每类：是/否/未知 + 证据>` | `<...>` | `risk-profile.md` |
| 验收条件 | `<可观察的通过信号；REQ / AS-id>` | `<...>` | `acceptance-samples.md / requirement-trace.md` |
| 测试维度 | `<normal / exception / boundary / extreme / distributed；分布式信号须推导>` | `<...>` | `test-strategy.md` |
| 风险档位与证据 | `<light / standard / high + 依据>` | `<...>` | `risk-profile.md` |

**提问记录（只列会改变结果的）**

| Q-id | 问题（一次一个） | 会改变什么（business / architecture / risk / acceptance） | 不同答案的后果 | 状态 |
|------|------------------|-----------------------------------------------------------|----------------|------|
| Q1 | `<待决问题>` | acceptance | `<选 A / 选 B>` | 已答 / 待答 / 转假设 A-1 / blocked |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | `<主要角色>` |
| 任务/旅程 | `<任务或用户旅程>` |
| 数据与实体 | `<关键实体与数据>` |
| 接口/集成 | `<对外接口或集成点>` |
| 质量属性 | `<性能/安全/可用性等>` |
| 约束 | `<合规、技术、组织约束>` |
| 未知 | `<尚未澄清的未知项>` |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-1 | `<可观察需求陈述>` | 用户 | P0 | `<可判定的通过信号>` | open |

## 2. 覆盖网格

> 状态 ∈ {Clear, Partial, Missing}。适用性 ∈ {必答, 条件, N/A}；N/A 必须在证据/处置给理由。

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | `<本 change 的功能边界是否说清>` | 必答 | Missing | `<证据或处置>` |
| 2 | 领域与数据模型 | `<实体、关系、所有权是否说清>` | 条件 | Clear | `<证据或处置>` |
| 3 | 交互与 UX 流程 | `<关键交互路径是否说清>` | N/A | Clear | N/A: `<理由>` |
| 4 | 非功能质量属性 | `<QAS / 预算是否说清>` | 条件 | Missing | `<证据或处置>` |
| 5 | 集成与外部依赖 | `<上下游与失败约定是否说清>` | 条件 | Clear | `<证据或处置>` |
| 6 | 边界与失败处理 | `<边界条件与失败路径是否说清>` | 必答 | Missing | `<证据或处置>` |
| 7 | 约束与权衡 | `<硬约束与已接受权衡是否说清>` | 必答 | Clear | `<证据或处置>` |
| 8 | 术语与一致性 | `<术语是否与词汇表/领域模板一致>` | 条件 | Partial | `<证据或处置>` |
| 9 | 完成信号 | `<何谓完成、谁验收是否说清>` | 必答 | Missing | `<证据或处置>` |
| 10 | 占位符/模糊表述 | `<是否残留不可判定的模糊表述>` | 必答 | Clear | `<证据/处置>` |

## 2′. 歧义扫描

> 固定 8 类：术语、边界、例外、度量、角色、时序、所有权、失败语义。  
> **适用**：未知度 ∈ {medium, high} **或** 风险 ∈ {high, critical} ⇒ 数据行 ≥4 且覆盖 ≥2 类；否则整节 `> N/A: <理由>`。  
> 每行处置必须落到问题卡（Q-id）、假设（A-id）或显式「接受」。

| # | 歧义类 | 候选缺口（原文 / 代码事实） | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置（Q-id / A-id / 接受） |
|---|--------|------------------------------|----------------|------------------------|---------------------------|
| 1 | 术语 | `<缺口>` | `<理由>` | WHEN … THEN … | Q1 |

## 2″. 示例映射

> 每个 P0 REQ 至少 1 个**用户能判断**的例子；禁止「系统应优雅处理」类不可判例子。

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-1 | `<一句话规则>` | WHEN … THEN … | `<无 / 问题>` | AS-1 |

## 3. 问题卡

> **来源**列枚举固定为 `{用户明确, 系统现状, Agent 推断, 接受推荐}`。  
> **Agent 推断**行在 DoR 前必须被用户回答，或转成假设（回答/默认假设列含 `A-id` 或「假设」字样）。

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | `<待决问题>` | `<会影响的决策>` | `<proposal/design/...>` | 3 | 3 | 9 | `<选 A>` | `<选 B>` | `<回答或未答>` | 用户明确 | `<默认假设>` | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | `<一条假设>` | `<依据>` | `<错了会怎样>` | `<如何验证>` | `<owner>` | open | `<YYYY-MM-DD>` |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | `<决策标题>` | `<结论>` | 用户 | `<影响的产物>` | decided |

## 6. DoR

- [ ] 网格无未处置 Missing
- [ ] 高影响问题已关闭
- [ ] 假设有影响与验证
- [ ] 验收可测
- [ ] 非目标明确
- [ ] 决策账本可追溯
- [ ] 需求画像已定
- [ ] REQ 条目已编号

## 7. 问题召回双统计

> G0 出口两项必须存在；写「0（已核对）」也算。  
> **漏问**：哪条证据本可提前发现。**加戏**：来源 + 处置。

| 指标 | 计数 | 清单（可写「无」） |
|------|------|-------------------|
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |


<!-- source: templates/assumptions.md (phase 0) -->
# Assumptions: <change-name>

**Change**: `<change-name>`
**Owner**: `<role-or-person>`

> 假设台账。状态域：open | validated | invalidated | expired

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | `<一条可证伪假设>` | `<依据或来源>` | `<若错误则影响验收/范围/设计的哪部分>` | `<命令、探针或人工核对>` | `<owner>` | open | `<YYYY-MM-DD>` |


<!-- source: templates/open-questions.md (phase 0) -->
# Open Questions: <change-name>

**Change**: `<change-name>`
**Owner**: `<role-or-person>`

> 未决问题台账。状态域：open | answered | deferred | rejected

| ID | 问题 | 为什么重要 | 阻塞哪个门禁 | Owner | 截止 | 状态 | 结论 |
|----|------|------------|--------------|-------|------|------|------|
| OQ1 | `<未决问题>` | `<若不回答会怎样>` | `<G0/G2/G3/... 或 无>` | `<owner>` | `<YYYY-MM-DD>` | open | `<结论或空>` |


<!-- source: docs/ext/risk-profiles.md (phase 0) -->
# 流程风险档位（light / standard / high）

**目标**：让日常小改动不再按大变更的文档深度执行，同时**不削弱**安全、正确性与测试门禁。
取值与清单的唯一机器可读落点 = [`openspec/ext/risk-profiles.json`](../../openspec/ext/risk-profiles.json)；
模板 = [`templates/risk-profile.md`](../../templates/risk-profile.md)。

## 1. 三档定义

| 档位 | 适用 | 不变量 |
|------|------|--------|
| `light` 轻量 | 小范围、低风险：无硬信号、软信号未达阈值、影响面可证有限 | 仍须 G0→G2→G3→G4→G5；仍须需求确认、正/负样本、已执行测试、审查与台账 |
| `standard` 标准 | 常规功能：至少 2 个软信号，或无法证明影响面有限 | 完整产物集（架构 / 选型 / 适应度 / 测试策略） |
| `high` 高风险 | 任一硬信号命中，或证据未知 | 标准 + 专项证据（安全 / 迁移 / 兼容 / 并发 / 回滚 / 隐私）+ 故障推导证据 |

**轻量不是"跳过门禁"**：它只是允许 `constituent-depth` / `test-strategy` / `selection-matrix` /
`architecture*` 等并列文档以**带理由的 N/A** 收口（`na_allowed_artifacts`），
而 `clarify` / `design` / `spec` / `acceptance-samples` / `equivalence-inventory` /
`acceptance-attack-list` / `contract` / `requirement-trace` / `qc-report` / `review-report` /
`workpad` / `evidence/test-results` / `evidence/coverage-matrix` **一律不得 N/A**。

## 2. 判定规则（不是按行数）

### 2.1 信号表

| 类型 | signal-id |
|------|-----------|
| 硬（任一命中 ⇒ high） | `authz` `security` `data-migration` `irreversible` `pii` `payment` `public-api-compat` `concurrency-distributed` |
| 软（计数 ≥ 2 ⇒ standard） | `infra-runtime` `cross-module` `user-facing` `observability` `test-infra` |
| 负向（只用于说明范围小） | `docs-only` `typo-only` `isolated-util` |

判定顺序：

1. 任一硬信号 `是` ⇒ `high`；
2. 任一信号 `未知`，或 `是` 但证据为空/占位 ⇒ 视为未知 ⇒ `high`（"有风险但证据不足 ⇒ 升级评估"）；
3. 软信号命中数 ≥ `soft_threshold`（默认 2）⇒ `standard`；
4. 其余 ⇒ `light`。

**声明档位不得低于计算档位**。声明更保守（更高）允许，但必须在 `升级理由` 写明原因。
文档里手写的 `计算档位` / `一致` 必须与脚本复算一致，否则 FAIL（禁止手写"通过"）。

### 2.2 轻量的硬护栏

- **影响面证据**：`§1 变更概览` 六项必须填写；`受影响能力数 ≤ 1`、`受影响模块数 ≤ 2`，
  `对外接口 / 数据结构迁移 / 权限安全 / 并发顺序` 四项必须为"否"；缺失或超限 ⇒ 声 `light` FAIL；
- 硬信号命中 ⇒ 声 `light` 直接 FAIL；
- 命中但证据占位 ⇒ 完成态 FAIL（plan 阶段可先升 high 继续）；
- `evidence/test-results.md` 必须有已执行测试记录（`exit=0` / `Tests run: … Failures: 0` / `OK`），N/A 不算；
- `acceptance-samples.md` 必须同时含 `positive` 与 `negative` 样本；
- 完成态（done）必需门禁 = G0/G2/G3/G4；归档态（archived）才额外要求 G5；
  必需门禁行必须 `结论=pass`、`verified=true`、`baseline-hash` 为 12 位十六进制。

## 3. 正反例（3 组 + 边界）

| # | 场景 | 期望 | 原因 |
|---|------|------|------|
| 1 | 纯文案修正，只改一个 README 段落；无鉴权/数据/接口/并发 | `light` PASS | 负向信号，软信号 0 |
| 2 | 小工具函数 + 已有等价测试；不跨模块 | `light` PASS | 负向 + 0 软信号；测试证据仍必须存在 |
| 3 | 给导出接口加"按部门筛选"参数，接口已对外开放 | `high` | `public-api-compat` 硬信号；还需权限边界分析 |
| 4 | 新增登录权限判断 / 数据回填 | `high`（声 light/standard 均 FAIL） | `authz` / `data-migration` 硬信号 |
| 5 | 跨两个模块 + 用户可见交互，但不碰权限/数据 | `standard` | 2 个软信号达阈值 |
| 6 | 说不清是否改权限、证据写 `—` | `high`（声 light FAIL） | 证据未知 ⇒ 升级评估 |

反例纪律：**不允许**用"改动小 / 行数少 / 用户说轻量"替代信号表；脚本只认信号与证据。

可持久复跑的示例（`classify` 会复算档位，单测会断言声明=计算）：

- [`examples/light-docs-typo.md`](examples/light-docs-typo.md) → `light`
- [`examples/standard-cross-module.md`](examples/standard-cross-module.md) → `standard`
- [`examples/high-api-permission.md`](examples/high-api-permission.md) → `high`

## 4. 使用

```bash
# 实际入口（/sdd 必须调用）：start 会判档位 + 加载 core/phase-0 规则包并写 .flow/route.json
python3 scripts/flow_gate.py start --change-dir openspec/changes/<name> --phase 0

# 只判档位（独立排查用）
python3 scripts/risk_profile.py check --change-dir openspec/changes/<name> --stage plan

# G2/G3/G4：产物、门禁、测试证据全核对（G0–G4）
python3 scripts/risk_profile.py check --change-dir openspec/changes/<name> --stage done

# 归档后：额外要求 G5（G5 不能当完成前置）
python3 scripts/risk_profile.py check --change-dir openspec/changes/<name> --stage archived

# 只复算一个 profile
python3 scripts/risk_profile.py classify --profile openspec/changes/<name>/risk-profile.md

# 量具自证（10 个正反例）
python3 scripts/risk_profile.py selftest
```

## 5. 校验边界（机判 vs 人判）

**机判**：档位一致性、硬信号拦截、必需产物存在/N/A 合法性、门禁行形状、测试执行标记、样本正负词。

**人判**：信号证据是否真实充分、影响面判断是否符合业务、轻量是否被滥用。
脚本不能证明"这个改动真的低风险"；它只能证明"声明与证据、产物、门禁一致"。


<!-- source: templates/risk-profile.md (phase 0) -->
# Risk Profile: <change-name>

**Change**: `<change-name>`
**声明档位**: `light`
**判定依据**: <一句话说明为什么是这个档位；不能只写"改动小">

> 档位只决定**并列文档的深度**，不决定是否执行门禁：三档都必须过 G0 / G2 / G3 / G4 / G5。
> 声明 `light` 前必须逐行填写风险信号表；有硬信号或证据不足 ⇒ 不得声明 light。

## 1. 变更概览

| 项 | 值 |
|----|----|
| 受影响能力数 | `<整数>` |
| 受影响模块数 | `<整数>` |
| 是否改变对外接口 | `<是/否>` |
| 是否改变数据结构 / 迁移 | `<是/否>` |
| 是否触及权限 / 安全 | `<是/否>` |
| 是否涉及并发 / 分布式 / 顺序 | `<是/否>` |

## 2. 风险信号表

> 每一个 signal-id 必须出现且只出现一次；`是否命中` ∈ {是, 否, 未知}。
> 命中或未知时 `证据` 必须给出可核对事实（文件路径 / 命令输出 / 配置键），不得写 `—` / `TODO`。

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|-----------|------|----------|------|------|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 否 | <文件/命令/配置> | <影响或 —> |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 否 | <...> | <...> |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 否 | <...> | <...> |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 否 | <...> | <...> |
| pii | 隐私数据 / 个人敏感信息 | 否 | <...> | <...> |
| payment | 支付 / 计费 / 对账 | 否 | <...> | <...> |
| public-api-compat | 对外接口 / 契约兼容性 | 否 | <...> | <...> |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 否 | <...> | <...> |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 否 | <...> | <...> |
| cross-module | 跨模块 / 跨能力联动 | 否 | <...> | <...> |
| user-facing | 用户可见行为 / 交互变化 | 否 | <...> | <...> |
| observability | 日志 / 指标 / 告警 / 可运维性 | 否 | <...> | <...> |
| test-infra | 测试基础设施 / 基准 / 变异 | 否 | <...> | <...> |
| docs-only | 纯文档 / 注释 / 文案 | 否 | <...> | <...> |
| typo-only | 纯拼写 / 格式修正 | 否 | <...> | <...> |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | <...> | <...> |

## 3. 档位判定

- 计算档位: `<运行 scripts/risk_profile.py classify 后填写>`
- 声明档位: `light`
- 一致: `<true / false>`
- 升级理由: `—`

> `计算档位` 由 `python3 scripts/risk_profile.py check --change-dir <dir>` 复算；声明档位不得低于计算档位。
> 声明高于计算档位（更保守）时，`升级理由` 必填。

## 4. 必留产物与门禁

> 本表供人读；机器核对以 `openspec/ext/risk-profiles.json` 的 required_artifacts / required_gates 为准。

| 项 | 类型 | 必需 | 落点 | 状态 |
|----|------|------|------|------|
| G0 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G2 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G3 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G4 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G5 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| 相关测试 | artifact | yes | `evidence/test-results.md` | `<pending / pass>` |

## 5. 不可走轻量路线的理由（声明 light 时必填）

- <若存在任一硬信号、证据未知、或无法证明影响面有限，写在这里并改为 standard / high；没有则写 N/A + 理由>

## 6. 升级触发条件

- <什么信号出现时本变更必须从当前档位升级；例如新增权限判断、新增数据迁移、接口不兼容>
