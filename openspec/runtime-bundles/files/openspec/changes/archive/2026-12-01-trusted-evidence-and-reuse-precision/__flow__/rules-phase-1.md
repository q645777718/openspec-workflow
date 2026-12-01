# Resolved rule pack — phase 1（Phase 1 设计 & 规约）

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
- AGENTS.md#SPEC 优先（规约优先于实现）与裁决优先级 → phase 1
- AGENTS.md#结构影响面证据（CodeGraph） → phase 1
- WORKFLOW.md#Phase 1: 设计 & 规约 (Design & Spec) → phase 1
- docs/glossary.md#架构工作（sdd-architecture-work） → phase 1
- docs/glossary.md#构成深度裁决（implementation-depth） → phase 1
- templates/design.md → phase 1
- templates/acceptance-samples.md → phase 1
- templates/equivalence-inventory.md → phase 1
- templates/acceptance-attack-list.md → phase 1
- templates/human-brief.md → phase 1
- templates/constituent-depth.md → phase 1
- templates/execution-contract.md → phase 1
- templates/requirement-trace.md → phase 1
- templates/selection-matrix.md → phase 1
- templates/architecture-fitness.md → phase 1
- templates/test-strategy.md → phase 1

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


<!-- source: AGENTS.md :: SPEC 优先（规约优先于实现）与裁决优先级 (phase 1) -->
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


<!-- source: AGENTS.md :: 结构影响面证据（CodeGraph） (phase 1) -->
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


<!-- source: WORKFLOW.md :: Phase 1: 设计 & 规约 (Design & Spec) (phase 1) -->
## Phase 1: 设计 & 规约 (Design & Spec)

**触发**: Phase 0 完成（需求已对齐）

**Agent**: `engineering-software-architect`（**主责**）+ `testing-acceptance-author`（**协同**：等价类/组合清单 + 验收样本集）+ `testing-acceptance-adversary`（**协同**：缺口攻击清单；Maker≠Checker）

**Skills**: `research` + `codebase-design` + `to-spec` + `to-tickets`

> **协同关系与派发顺序（判据 = 输入依赖，可逐条核对）**：
> ① **主责专家先被派发**，产出**规约集草稿**（含 Validation Matrix 与 Definition of Done）；
> ② **协同专家后被派发**，其**输入 = 主责专家的产出**（规约集草稿）—— 无草稿则本阶段不可派发协同专家；
> ③ **不得并发**：协同者的输入即主责者的产出 ⇒ 二者是**依赖关系**而非可并行关系（本流水线不承认并行派发）。
> 二者均为 Phase 1 的产物 ⇒ 同受 `G2` 的验收。**阶段数不变**（Phase 1 内协同，不新增阶段与门禁）。
> **失序的后果**：先派协同专家 ⇒ 它没有可读的判据，只能凭空发明 ⇒ 产出不满足「以判据为准」的前提。

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段**不单设门禁**（其验收由 `G2` 承担）；**阶段预算** = 60 min（阶段预算**不是**门禁条目）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）

### 执行步骤

```
① research — 后台调研：需求 vs 现有代码库（对照一手来源，产出调研笔记）
①′ 结构影响面证据（CodeGraph；命中强制触发时强制，否则 N/A + 理由）—— 决策语义见 AGENTS「结构影响面证据」：
   ├─ 触发判定：① Seam/模块边界/对外公共接口；② 跨 seam/新基础设施/跨进程；③ 架构体检加深 brief
   ├─ `scripts/ensure-codegraph.sh --check`（失败 → blocked 或先安装钉死版本）；目标仓 `codegraph status`
   ├─ 未 init → blocked（人跑 `codegraph init`）；MCP 不可用且 CLI 可用 → CLI 降级并记台账
   ├─ `codegraph explore "…"` 或 MCP 等价；**禁止**把全量 `codegraph index` 作为本步骤默认（日常增量 auto-sync；必要时 `sync`）
   ├─ 命令 + 实际输出摘要 → design「结构影响面证据」**并**写入 `architecture-fitness` §3（Seam 行）；proposal 可引用模块级结论；**路径/源码不得进 specs**
   ├─ CodeGraph 不可用 → 通用兜底命令 + **实际输出** 写入 §3；双无 ⇒ `architecture-fitness` ADVISORY（`--strict` FAIL）
   └─ 拒装 → 显式假设 + workpad 遗留风险；**禁止**伪造成已评估
①″ 选型顺序（四步闸；产出 `selection-matrix` §0）—— 决策语义见 AGENTS「结构影响面证据」选型顺序句：
   ├─ ① 明确决定因素 → ② 查本地实现（至少「沿用现状」与「最小扩展」）→ ③ 有缺口再外查（须回答「改变哪个选择」）→ ④ 最小实验定案
   ├─ 默认本地优先；外查只在有缺口时发生；非技术选型可 §0 N/A 但 ② 沿用判定仍须一句话
   ├─ design §3 填「证据来源 / 本地满足硬约束」；`architecture-fitness` §3 只链到 §0 ③，不复制选型正文
   └─ 机械核 = `python3 scripts/verify.py selection-order`（advisory；`--strict` 升 FAIL）
② codebase-design — 模块接口设计：
   ├─ 确定 Seam（接缝位置；须对照 ①′ 摘要佐证真/假 seam）
   ├─ 应用删除测试（验证模块深度）
   ├─ 依赖注入（不在内部创建依赖）
   ├─ 返回结果（不产生副作用）
   └─ 小接口面积
③ to-spec — 把 Phase 0 对齐结论综合成规约文档（不做访谈）
④ to-tickets — 生成执行契约：tracer-bullet 垂直切片 tickets + 阻塞边（blocking edges）
⑤ 新术语入表自查（advisory，但**必须记录结论**）：
   ├─ 提取本 change **引入或改义**的机制术语（规约集与契约中的加粗术语）
   ├─ 逐条在词汇表 `docs/glossary.md` 检索 —— 判据：命中率 100%，且命中条目含 `_Avoid_` 反例清单
   ├─ 未入表 → 在同一 change 内补入词汇表条目（含反例清单）
   └─ 已入表但语义有变 → 在同一 change 内回写该条目（SPEC 优先的同构条款，回写触发 drift 见 `AGENTS.md`）
⑥ 副本同步条自查（**仅规则变更类 change**；本步骤只负责**写入**，其核对是 Phase 2 的 **fatal** 项）：
   ├─ 判据：本 change 是否改动**规则层规则**（规则文档 / 执行文档 / 词汇表 / 配置清单）？
   ├─ 是 ⇒ 在**承载该改动的 capability** 的 `## Definition of Done` 中写入一条：
   │   「**运行时副本已同步，且其派生标记的 `revision` 已更新**」（措辞为"**至少一份**"：其余 capability 以**引用**覆盖，不逐份复制）
   └─ **落地顺序**：副本同步必须晚于规则集的**末次写入**（副本是编译产物：规则集先冻结、副本后同步）；
       未获用户显式授权时，该条按**降级条件**处理，并在规约中标注"未授权时按降级条件处理"（判定规则见 `AGENTS.md`）
```

### 产出
- `openspec/changes/{name}/specs/` — 规约
- `openspec/changes/{name}/design.md` — 设计说明（Seam 与删除测试、裁决记录、落地顺序与实现说明）。**是 `G2` 被审产物集的成员**，且是"资产角色名 → 文件"映射的权威之一 ⇒ **在配置清单的产物注册表中必须有声明**（含 `required` 与 `path`），否则该门禁的成立条件不完整
- `openspec/changes/{name}/acceptance-samples.md` — **验收样本集**（协同产物：把每条「通过判据」展开成具体输入与预期，含正常与异常两侧）。**是 `G2` 被审产物集的成员** ⇒ **在配置清单的产物注册表中必须有声明**（含 `required` 与 `path`），且其 glob 必须进该门禁的机器可读文件集合
- `openspec/changes/{name}/equivalence-inventory.md` — **等价类/组合清单**（样本作者起草；对抗可增补；样本须映射行 ID）。**G2 fatal**（见 `acceptance-coverage-completeness`）
- `openspec/changes/{name}/acceptance-attack-list.md` — **缺口攻击清单**（验收对抗者）。**G2 fatal**
- **边界类覆盖义务**：验收样本集须**按适用边界类成组覆盖**（每个本 change 新增/修改的 seam；不适用类须声明理由；清单与判据见 `test-quality` R1/R2）
- **完备度义务**：清单映射 + 对抗关闭 + 活库勾选（见 `acceptance-coverage-completeness`）；密度对照为 advisory
- `openspec/changes/{name}/execution-contract.md` — 契约（tickets 形式，Phase 3 按依赖序执行）
- `openspec/changes/{name}/human-brief.md` — **人读摘要**（与 design/spec **同轮出口**；主写 = `engineering-software-architect`）。**是 `G2` 被审产物集成员**；形状见 `templates/human-brief.md`；**非**行为权威
- `openspec/changes/{name}/constituent-depth.md` — **构成深度表**（与 design **同轮出口**；主写 = `engineering-software-architect`；design 固定节摘要并**链接**本文件为权威）。**是 `G2` 被审产物集成员**；形状见 `templates/constituent-depth.md`；与 `DEEPENING` 正交
- 模板扫读节：填写 `proposal` / `design` / `tasks` 时须保留模板「扫读摘要」节（不得删节）

### 边界
- ✅ 只定义问题域、Seam、spec、contract；全文使用 CONTEXT.md 词汇；人读层与 Agent 向规约**双受众并存**
- ❌ 不写实现代码；spec 不含具体文件路径或代码片段；不改变 Phase 0 确认的需求范围；不以 `human-brief` 偷换 spec 权威

### 质量要求
- **领域术语**使用 `CONTEXT.md`；**机制术语**使用 [`docs/glossary.md`](docs/glossary.md)（唯一权威定义点，不造同义词）
- 模块接口必须明确 seam 位置
- 术语入表自查已执行并记录结论（见执行步骤 ⑤）
- 规则变更类 change 的副本同步条已写入**至少一份**规约的 `Definition of Done`（见执行步骤 ⑥）

---


<!-- source: docs/glossary.md :: 架构工作（sdd-architecture-work） (phase 1) -->
## 架构工作（sdd-architecture-work）

**架构驱动**:
决定架构形状的约束或质量属性（团队规模、流量、一致性、可用性、安全、运维能力、交付时间、成本等）；不是技术偏好。
_Avoid_: 技术选型理由、最佳实践

**质量属性场景（QAS）**:
用「刺激 → 期望响应 → 度量」描述一条非功能要求，并映射到架构机制与至少一个可执行检查。
_Avoid_: 非功能需求（表述过泛）、性能指标

**适应度函数（fitness function）**:
对架构约束的可执行检查（测试、脚本、指标断言、契约测试），用于证明架构机制仍在生效。
_Avoid_: 单元测试、覆盖率

**走通骨架（walking skeleton / W0）**:
跨 seam、新基础设施或跨进程契约 change 的首张票：用最薄端到端路径验证架构假设。
DoD 层必须是 L3；失败回 Phase 1 改架构。
_Avoid_: 骨架代码、脚手架、最小 demo

**架构与风险轴**:
Phase 4 的第三审查轴：ADR 一致性、边界与耦合、数据所有权、失败模式、安全、可运维性、复杂度。
首轮 advisory；与 Standards / Spec 轴分列，不合并排序。
_Avoid_: 架构评审、技术评审（表述过泛）

**结构影响面证据**:
命中强制触发时，架构师须用 CodeGraph（MCP `codegraph_explore` 或同版本 CLI）产出的**可复跑**影响面记录：命令 + 实际输出摘要，写入 design 固定节（proposal 可引用）；模块级结论可进提案，**路径/源码片段不得进 specs**。
_Avoid_: 影响分析散文、口头 blast radius、无命令的猜测清单

**CodeGraph 迁移契约**:
工具链随仓可复述的安装约定：钉死 `@colbymchenry/codegraph@<semver>` + 仓库 ensure/bootstrap 脚本 + openspec-init 默认生成项目级 MCP 模板 + 目标仓 `codegraph init`；索引 `.codegraph/` 为可再生派生物；**不** vendor 引擎源码、**不**以本机全局安装为唯一故事。
_Avoid_: 随便装一个 codegraph、只写 README 不交脚本、把 MCP 源码拷进业务仓

**CodeGraph 索引同步**:
`init` 全量建图一次；之后默认文件监视器**增量** auto-sync；`sync` 为手动增量；`index` 为全量重建（损坏/漂移/CI 干净基线）。禁止把「每次 Phase 1 派发先全量 index」写成规程默认。
_Avoid_: 每次全量拉取、每次重建知识图谱

**上下文清单（context manifest）**:
按阶段声明「必读 / 禁读 / 可写路径、上游产物、上下文预算、输出」的清单。
_Avoid_: 上下文管理、提示词清单

**流水线遥测（pipeline telemetry）**:
从台账进度条目聚合出的阶段耗时、attempt、返工模式、门禁失败与各轴发现数。
_Avoid_: 指标看板、统计报表


<!-- source: docs/glossary.md :: 构成深度裁决（implementation-depth） (phase 1) -->
## 构成深度裁决（implementation-depth）

**构成深度裁决**:
进实现前强制声明能力**构成层**各层应 `deep` / `shallow` / `N/A+触发` 的纪律；堵住「只验已声明接线、漏掉该深做却未声明的层」。与模块接口加深（`DEEPENING`）**正交**。
_Avoid_: 用人设 prompt 库冒充深度裁决、用 DEEPENING 报告冒充构成深度表

**构成深度表**:
Phase 1 权威产物（约定文件名 `constituent-depth.md`）；架构师主笔；design 仅摘要并链接。每层须深度取值；种子层不适用须逐行 `N/A+理由`，不得删行。
_Avoid_: 只在 design 散文里提一句「要做深」、无表无映射

**构成层 deep**:
本 change 必须做成的构成层；须映射 ≥1 个 Validation Matrix 行 ID（或 DoD 条），且 G3 须有可复跑**证据落点**形状核对。
_Avoid_: 只标 deep 无证伪、用「以后补测试」充映射

**构成层 shallow**:
本 change 刻意浅做的构成层；**必须**写 `upgrade:` 升级触发条件，缺则门禁不通过。
_Avoid_: 只有理由没有触发、与刻意简化注释的 `upgrade:` 纪律脱钩

**构成深度整表 N/A**:
整份构成深度表的合法免填出口：仅纯文档/措辞/词汇表同步，或仅改门禁接线且不引入新可执行行为/产物语义；须理由 + 触发条件。
_Avoid_: 静默不交表、用「太小了」无条件跳过

**构成深度空心形状核对**:
对标 `deep` 行的证据落点做可复跑形状核对（声明存在、字段非空、禁止纯占位词作唯一证据）；**不**做全仓语义读码 / AST stub 扫（V1）。
_Avoid_: 任务勾选即完成、用语义审冒充本条机械门禁

**业务落地主路径**:
强制主路径：业务结果必须映射到方案机制与可证伪验收，且选型/架构按触发探深后，才允许进入实现。与构成深度表（能力构成层 deep/shallow）**正交**。
_Avoid_: 用构成深度表冒充业务已能落地、只写方案不写业务结果

**业务落地映射**:
需求拆解中的表：业务结果 ↔ 方案机制 ↔ Validation Matrix/样本 ID；design 须有「机制如何支撑」节回链。
_Avoid_: 只列功能愿望没有机制、映射列留空占位

**业务落地主路径 N/A**:
整条业务落地主路径的合法免检出口：仅纯文档/措辞/词汇表同步，或仅改门禁接线且不引入新可执行行为/产物语义；须理由 + 触发条件。
_Avoid_: 静默跳过映射、用「太小了」无条件免检


<!-- source: templates/design.md (phase 1) -->
# Design: <change-name>

**Change**: `<change-name>`
**范围权威**: `proposal.md` + Phase 0 对齐记录 + 相关 ADR
**前置假设**: <实现前必须成立的外部条件；没有则写“无”>

> 本模板是 Phase 1 设计说明的权威形状。小型 change 可对不适用章节写“N/A + 理由”，但不得删除章节标题。

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | <入口 → 核心 → 出口> |
| 关键 seam | <1–3 个> |
| 难回退决策 | <一条或「无」> |
| 人读 brief | 已与本设计同轮产出 / 路径见 change 根 `human-brief.md` |
| 构成深度 | 权威见 change 根 `constituent-depth.md`（本设计仅摘要+链接；与 DEEPENING 正交） |
| 业务落地 | 拆解「业务落地映射」权威；本节须含「机制如何支撑」；**禁止**用构成深度表冒充 |

## 0. 填写顺序（AI 填 / 人工逐步确认）

> **禁止**一次写完全文再请人审。每步完成后暂停，等人确认「OK / 修改意见」再进入下一步。
> **渐进承诺**：S_k 未 `human-ok` 不得宣称 S_{k+1..} 完成。上游步骤修改后，下游 MUST 标 `stale`；**带 stale 不得进入 G2**。

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + proposal Non-Goals / 主路径（可引用） | 范围遗漏或越界 | pending / human-ok / stale |
| S2 | §4 Seams + §7 API/Contract（**契约左移**：跨端 change 本节 human-ok 前不得开实现票） | 边界与兼容性；契约是否可驱动 AS/测 | pending / human-ok / stale |
| S3 | §2 QAS + §3 候选 + §5 决策/ADR | 难回退是否够硬 | pending / human-ok / stale |
| S4 | §6 失败模式 + §10 W0 + §12 落地顺序 + §14 逻辑流 | 逻辑断层与闭环 | pending / human-ok / stale |
| S5 | 转入 `acceptance-samples.md` + `execution-contract.md` | 可测性与票粒度 | pending / human-ok / stale |

> 状态行仅会话提示；**权威状态仍在 workpad**。

## 1. Architecture Overview

<一段文字 + 文本架构图；说明入口、核心模块、存储/消息、外部依赖、数据流。>

```text
[入口] → [核心模块] → [存储/消息] → [出口]
```

## 2. Architecture Drivers / Quality Attribute Scenarios

> 架构选型由质量属性驱动，而不是由技术偏好驱动。每个高优先级场景必须映射到机制与可执行检查。  
> **高优先级 QAS 的 fitness check 必须是「命令 + 阈值/断言」**（反引号命令或已声明工具）；**禁止**写「人工对照 / 人工检查」冒充可执行核对。细节与证据落点见本 change 的 `architecture-fitness`（QAS fitness 节）。

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 | <刺激> | <响应> | <度量> | <机制> | <可执行命令 + 频率/断言> |
| QAS-2 | … | … | … | … | … |

**不适用声明**（仅当本 change 不涉及架构决策时）：<N/A + 理由>

## 3. Candidate Options and Trade-offs

> 难回退决策至少两个候选；每个候选必须写清驱动因素、优点、代价、可逆性、否决理由与改选触发。

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 | 证据来源（本地 / 外查 / 实验） | 本地满足硬约束?（是 / 否 / 部分） |
|------|----------|------|------|--------|-----------------|--------------|--------------------------------|--------------------------------------|
| A 沿用现状或最小扩展 | <因素> | <优点> | <代价> | 高/中/低 | 采纳 / 否决：<理由> | <何时重新评估> | 本地 / 外查 / 实验 | 是 / 否 / 部分 |
| B | … | … | … | … | … | … | … | … |

> 候选至少含「沿用现状」或「最小扩展」，除非整表 N/A。选型顺序权威 = `selection-matrix` §0（约束 → 本地 → 外查 → 实验）。

## 3′. 机制如何支撑（业务落地支撑）

> 回链拆解「业务落地映射」各行：被采纳方案的机制如何支撑每条业务结果。  
> **禁止**用构成深度表勾选冒充本节。无新行为语义写 N/A + 指向拆解主路径 N/A。

| 映射行 ID | 支撑说明（机制 → 可观察结果） |
|-----------|------------------------------|
| BL1 | … |

## 4. Seams

> 影响面证据（CodeGraph 或兜底命令 + 实际输出）**指向**同 change 的 `architecture-fitness` §3；本节只定 seam 形状，不把证据散文留在此处了事。

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据（→ architecture-fitness） | 下游实现票（T-id） |
|------|------|----------------|----------|--------------------------------------|---------------------|
| S1 | <模块/边界> | <输入、输出、错误模式、不变量> | <删除该 seam 后哪个能力消失或哪个测试失败> | <§3 行 ID / N/A+理由> | <T01 / —> |

## 5. Decision Records

> 只记录“难回退 + 无上下文会费解 + 真有取舍”的决策。普通决策可一句话；架构关键决策必须落 ADR。

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 | A / B | <选择> | <理由> | ADR-NNNN / — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 超时 / 重试 / 重复 / 部分失败 / 下游不可用 | … | … | … | … |

### 结构影响面证据（CodeGraph）

> 命中三触发（Seam/模块边界/对外公共接口；跨 seam/新基础设施/跨进程；架构体检加深）时强制；否则 `N/A + 理由`。路径/源码可留在本节与 workpad，**不得**写入 specs。

| 字段 | 值 |
|------|-----|
| 触发？ | 是 / N/A + 理由 |
| 查询 | `<explore 问句或符号>` |
| 命令 | `codegraph explore "…"` 或 MCP `codegraph_explore` |
| 摘要 | callers/扇出/跨模块边（模块级）；原始输出可附 change/evidence/ |
| 对设计的含义 | 如何改写 §4 seam / §10 W0 / 上表「影响范围」列 |

## 7. API / Contract Changes

> **条件强制（契约左移）**：若本 change **跨 FE·BE / HTTP·MQ·事件**，本节必须给出接口契约（OpenAPI 或等价）或可驱动测试的契约草案；不适用写 **N/A + 理由**。未 human-ok 前不得开实现票。

| 契约 | 变更 | 兼容性 | 验证 |
|------|------|--------|------|
| <HTTP/MQ/事件/内部接口> | <新增/修改/删除> | 向后兼容 / 破坏性 | <契约测试/样本> |

**跨端契约适用？** 是 / 否（若否：N/A 理由：…）

## 8. Data Model Changes

> **条件强制**：若触及持久化模型，须含 DDL 或迁移草案；不适用写 **N/A + 理由**。

<新增表/字段/索引/迁移；数据所有权；保留与删除策略。无则写“无”。>

**持久化适用？** 是 / 否（若否：N/A 理由：…）

## 9. Migration Strategy

<灰度、开关、双写、回滚、数据迁移、兼容窗口。无则写“无”。>

## 10. Walking Skeleton / Viability Spike (W0)

> 跨 seam、新基础设施、跨进程契约必须有 W0；单模块 change 可写“N/A + 理由”。

| 字段 | 值 |
|------|-----|
| 待验证假设 | <架构假设> |
| 最薄路径 | <入口 → 核心 → 存储/消息 → 出口> |
| 退出判据 | <端到端层通过；命令 + 输出> |
| 失败路由 | <回到 Phase 1 修改哪个决策> |
| 票号 | W0 |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D1 | <流量/团队/延迟/成本阈值> | <新 ADR / 拆分 / 替换> |

## 12. Landing Order

1. <W0 走通骨架>
2. <基础能力>
3. <核心切片>
4. <加固与验收>

## 13. 质量属性覆盖自查

- [ ] 每个高优先级 QAS 有机制与 fitness check，或有“不适用 + 理由”
- [ ] 每个难回退决策至少两个候选，或有“Phase 0 已决策 + 编号”
- [ ] 每个候选有可逆性与改选触发
- [ ] 失败模式覆盖超时/重试/幂等/部分失败
- [ ] 跨 seam change 有 W0 或 N/A + 理由
- [ ] §0 S1–S5 无 stale 带入 G2
- [ ] §14 主路径逻辑流已填或 N/A + 理由

## 14. 主路径逻辑流（逐步）

> 跨 seam / 跨进程 / 跨 MQ change **必填**；单模块可写“N/A + 理由”。用于人查逻辑断层（非 Java DAO 分层教条）。

| 步 | 输入 | 处理 / 不变量 | 输出 | 失败分支 |
|----|------|----------------|------|----------|
| 1 | <入口刺激> | <裁决/校验> | <下游消息或状态> | <错误码 / 补偿> |
| 2 | … | … | … | … |

## 15. 设计期探针（可选）

> 对应「可执行探针」：在实现前对契约/迁移/配置做 dry-run。无则写“无”。

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| <名称> | `<dry-run 命令>` | <通过判据> | 回 §3/§5 改决策 |


<!-- source: templates/acceptance-samples.md (phase 1) -->
# 验收样本集模板（复制到 `openspec/changes/<name>/acceptance-samples.md` 后改写）

**产出者**: Phase 1（`testing-acceptance-author`）  **消费方**: Phase 3 实现专家（测试来源）
**同轮纪律**: 宣称可进 Phase 2 / `designed` 前，本文件必须与 `design.md` **同轮非空**；禁止「先 designed、后补 AS」。
**对抗视角**: 产出偏空值/并发/回滚/越权，不是实现者自证。
**返工 HITL**: 优先附相对上轮 **delta**（变更摘要 + 改动行），禁止每次要求人通读全文。
**说明**: 每条判据至少一个正常路径样本与一个边界/异常路径样本；与规约 Validation Matrix ID 对齐；每行须有 verify 列与 **层** 列。

| 判据 | 层（L1/L2/L3） | VERIFY（可执行命令，或 `N/A` + 理由） | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） |
|------|----------------|--------------------------------------|--------------------------|------------------------------|
| `<PREFIX>-R1-1` | L1 | `example-command …` | … → 通过 | … → 失败 |
| `<PREFIX>-R2-1` | L2 | `N/A` — 由他票静态存在性覆盖 | … | … |

> 跨 seam 主路径至少一行 **L3**。Phase 3 落码时测试名宜可追溯 `AS-<判据ID>`（或等价），禁止多行糊成一个不可定位测试。

## REQ ↔ AS 映射

> 将 `clarify.md` / `requirement-trace.md` 中的 REQ-ID 映射到本文件判据行；不改上方主表结构。G2 核对 REQ→AS；缺映射记 advisory（`--strict` 升 FAIL）。

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-1 | `<PREFIX>-R1-1` | … |

## Failure ↔ AS 映射

> 设计中每个对外错误码 / 失败模式至少一行 AS；无则 G2 advisory 或升 Blocking（导致不可测时）。

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| <TIMEOUT / 4xx / 补偿失败 …> | `<PREFIX>-R…` | … |

## seam × 边界类勾选

> 类目权威见 `test-quality` R1（**10** 类）。不适用写 N/A + 理由。覆盖数 + 已声明不适用数 = 10。
> 有会话/缓存/多窗口 → 默认适用「清洁上下文」；跨存储/中间件/双链路 → 默认适用「耦合链路」；写出标称 N → 默认适用「量级阶梯」（须 N 与 k·N 或外推票）。
> **故障推导**见 `test-strategy` §4′ / §4″；**本表只落样本，不重复定义 10 类**。

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S1 | AS-… / N/A | … | … | … | … | … | … | … | … | … |

## 非功能 / 质量属性样本

> 架构驱动不是“写在设计里就算”，必须有一条可执行检查。每个高优先级 QAS 至少一行。

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 性能 | L2 | `<压测/指标断言命令>` | 峰值 1× → P99 达标 | 峰值 3× → 背压生效、不丢数据 |
| QAS-2 并发/幂等 | L2 | `<并发/重复提交测试>` | 单次 → 成功一次 | 并发/重复 → 只成功一次 |
| QAS-3 安全 | L2 | `<权限/越权测试>` | 有权限 → 通过 | 越权/未认证 → 拒绝 |

## 走通骨架（W0）

> 跨 seam / 新基础设施 / 跨进程契约 change 必填；单模块 change 可写“N/A + 理由”。

| 字段 | 值 |
|------|-----|
| 门闩 | 最薄端到端路径一句话（入口 → 核心 → 存储/消息 → 出口） |
| VERIFY | 可复现命令或脚本 |
| 完成层 | L3（端到端） |
| 禁止 | 常见冒充完成方式（只单测、只启动、只 mock） |

## 闭环门闩（跨 seam / 跨进程 change 必填）

| 字段 | 值 |
|------|-----|
| 门闩 | 主路径全链路一句话 |
| VERIFY | 可复现命令或脚本（L3） |
| 禁止 | 常见冒充完成方式（只单测、只启动、只 mock） |

### 闭环 hop 证据（强制；由 `business-closed-loop-check` 填写）

> 推荐落点：`evidence/closed-loop.md`（本表可链接引用）。  
> **Existence ≠ Integration**：两边模块都存在 ≠ WIRED；必须证明调用/触发边。  
> 主路径任一 `BROKEN` 且未 `ACCEPT_WITH_RISKS`（风险入台账）⇒ **不得**宣称闭环门闩过线。

| hop-id | 声明边（from → to） | 来源（IX/AS） | CodeGraph 命令摘要 | 结论 | 处置 |
|--------|---------------------|---------------|-------------------|------|------|
| H1 | … → … | IX1 / AS-… | explore "…" | WIRED / BROKEN / N/A | — / 回流票 / ACCEPT_WITH_RISKS |

- 结论域仅 `{WIRED, BROKEN, N/A}`；`N/A` 必须写理由。
- 非跨 seam：整节写 `N/A + 理由`（不得静默省略）。

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | 移除保护 / 注入缺陷 | 对应检查变红 | `<PREFIX>-R…` |
| 回滚 | 恢复 | 复绿 | 同上 |
| 证据 | 命令 + 输出入 workpad / evidence | 非口头 | 同上 |

> 本 change 新增的适用边界类至少各绑 1 条种红证据到具体 AS-id。

## 样本缺口

- **本 change**：矩阵项均有 AS 行则缺口 = 0；否则列出 ID 与触发条件（下次修改时补齐）。


<!-- source: templates/equivalence-inventory.md (phase 1) -->
# 等价类/组合清单（复制到 `openspec/changes/<name>/equivalence-inventory.md`）

**产出者**: `testing-acceptance-author`（对抗者可增补行）  
**纪律**: 先本清单，后 `acceptance-samples.md`；每条样本须填「清单行 ID」。

| 行 ID | 维度 | 等价分区 / 组合 | 期望行为要点 | 覆盖（AS-id / 推迟+触发） |
|-------|------|-----------------|--------------|---------------------------|
| INV-1 | （例）角色 | Owner / Member / Viewer | … | |
| INV-2 | （例）状态 | empty / steady / terminal | … | |

## 活库勾选

> 对照目标项目 `docs/testing/missed-test-probes.md`（或 design 声明的替代路径）。

| 探针 ID | 处置（已覆盖 AS-id / N/A+理由） |
|---------|----------------------------------|
| P-… | |


<!-- source: templates/acceptance-attack-list.md (phase 1) -->
# 缺口攻击清单（复制到 `openspec/changes/<name>/acceptance-attack-list.md`）

**产出者**: `testing-acceptance-adversary`（不得与本 change 样本作者同一产出身份）  
**关闭**: high → 补 AS 或改上游判据；low → 可推迟（触发条件）；未分级/未处理 = G2 fatal

| 攻击 ID | 描述 | 严重度 | 依据（清单行/活库） | 关闭动作（补 AS / 改判据 / 推迟+触发） |
|---------|------|--------|---------------------|----------------------------------------|
| ATK-1 | … | high/low | INV-… / P-… | … |


<!-- source: templates/human-brief.md (phase 1) -->
# 人读摘要: <change-name>

> **受众**：人类审阅者（PM / 架构 / 评审）。  
> **权威**：行为与验收仍以 `specs/`、`execution-contract`、`tasks` 为准；本文只做人读扫读，**不得**引入未在规约出现的新行为。  
> **纪律**：禁止文件路径与代码片段；短句；答案前置。

## 一句话问题

<用一句可观察的话说明本 change 要解决什么痛点。>

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | … | … |

## 不做

- …

## 验收一句话

<人类如何判断「做完了」：一句可核对的话（可指向 G-/门禁，不写实现细节）。>

## 任务依赖概览

```text
T01 → T02
   └→ T03
```

> 细节与 blocking edges 以 `execution-contract.md` / `tasks.md` 为准。


<!-- source: templates/constituent-depth.md (phase 1) -->
# 构成深度表: <change-name>

> **权威**：本文件（design 仅摘要并链接）。  
> **主笔**：`engineering-software-architect`；对抗者可攻漏层/错标 shallow（并入验收攻击清单）。  
> **与 DEEPENING 正交**：模块接口加深不在本表 fatal；可选「架构加深」行仅作链接。  
> **整表 N/A**：仅当纯文档/措辞/词汇表同步，或仅改门禁接线且不引入新可执行行为/产物语义——勾选下方并填理由+触发；否则填表。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：<…>  
- **触发条件**：下次引入可执行行为/新产物语义时强制填表  

> 若勾选整表 N/A，下方种子表可留空；校验器只核对本节三件套。

## 构成层

> **种子层不得删行**；不适用写 `N/A` + 理由（触发可写在理由或 upgrade 列）。  
> **深度** ∈ {`deep`, `shallow`, `N/A`}。  
> `deep` → **VM/DoD 映射**与**证据落点**必填。  
> `shallow` → **upgrade:** 必填。  
> 可在种子之后**增列**自定义层。

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | | | | | |
| L2 | 领域/业务逻辑 | | | | | |
| L3 | 持久化 | | | | | |
| L4 | 身份/立场 | | | | | |
| L5 | 可观测/运维 | | | | | |
| L6 | 评价/样本 | | | | | |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design DEEPENING/候选节 | | | |

<!-- 增列时复制下行并改掉层名与取值；勿把「deep/shallow/N/A」字面留在深度列。
     示例（注释内，校验器会忽略）：L8 | 自定义层名 | deep | 理由 | | 证据落点 | VM-ID |
-->


<!-- source: templates/execution-contract.md (phase 1) -->
# Execution Contract 模板（复制到 `openspec/changes/<name>/execution-contract.md` 后改写）

**Change**: `<name>`
**Status**: designed | awaiting-human | in-progress | …
**Owner**: （Phase 3 执行专家 slug，或文档票用 —）
**输入**: proposal.md、design.md、规约、acceptance-samples.md（**双输入**：无 AS 不得开实现票）
**范围权威**: Phase 0 对齐记录
**Blocked by（change 级）**: …
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief
**角色锁**：Phase 3 **禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行 / 并行约束：本流水线**不允许并行派发**；按 blocking edges 逐张推进。
- 垂直切片原则：每张票贯穿所需层，可独立 demo / verify。
- **W0 优先**：跨 seam / 新基础设施 / 跨进程契约 change，W0 走通骨架必须先于所有功能票；跨端契约 change 的 W0 宜为「契约 + 最薄可执行测」（L3）。
- **契约左移票序（跨 FE·BE / HTTP·MQ 契约 change 默认）**：`W0(契约+最薄测) → 契约/AS 就绪 → 实现票 → 联调回修（若红） → [可选]发布校验`；契约与 AS 未 human-ok 不得开实现票。
- **联调回修**：L2/L3 红须诊断摘要 + 迭代计数；默认 max 3，达上限 `blocked` 或 `ACCEPT_WITH_RISKS`。
- 禁止水平切片（先写所有表 / 所有接口 / 所有测试）。

## 1. W0 — Walking Skeleton / Viability Spike

- **Title**: 最薄端到端路径
- **What it delivers**: 入口 → 核心 → 存储/消息 → 出口的最小可运行链路；验证架构假设。
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: …
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `path/…`
- **AS refs**: （W0 对应 AS 行 id，逗号分隔；**必填**）
- **implementation notes**: 只实现最小字段与一条成功路径；不做功能扩展。
- **Acceptance criteria**:
  - [ ] AS「走通骨架」verify 全绿
  - [ ] 失败时回 Phase 1 修改架构决策
  - [ ] 证据（命令 + 输出）入台账

> 单模块、无跨 seam 的 change：可省略 W0，但必须在切片说明写“W0 N/A + 理由”。

## 2. T01 — `<capability-or-slice>`

- **Title**: …
- **What it delivers**: …
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `engineering-…` 或 —
- **attempt**: 0
- **DoD 层**: L1 | L2 | L3   ← 跨进程/MQ/UI 默认 L3；仅静态可 L1
- **落地文件集**:
  - `path/…`
- **AS refs**: `<PREFIX>-R…`, …（**必填**；无 AS refs 不得标 `in-progress`）
- **implementation notes**: （待 Phase 3）测试名宜 `AS-<id>` 可追溯
- **Acceptance criteria**:
  - [ ] `<PREFIX>-R…` …
  - [ ] 边界类适用行有 AS 双向样本可复造
  - [ ] 对应 QAS 的 fitness check 已执行（或 N/A + 理由）

#### 改前读路径（必填）

- **CodeGraph**：`<命令>` + 输出摘要（入口 / 调用者 / 状态写入点 / 相邻测试）；或 `N/A: <理由>`
- **复用实现**：`path:line` + 复用哪部分 + 必须改变哪部分；或 `N/A: <理由>`
- **静态图盲区**：Spring 装配 / 消息订阅 / DB 迁移等 → 配置或集成测试补证命令；或 `N/A: <理由>`

#### 改中走真实入口（必填）

- **失败用例（调用方）**：`<测试名>` + 红输出指针（证据路径或台账锚点）
- **实现后**：正常 1 次 + 失败 1 次（各写命令 + 输出指针）
- **改接口**：消费者编译 / 契约测试结果；或 `N/A: <未改接口>`
- **改状态**：持久化核对结果；或 `N/A: <未改状态>`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：…（可写「无」）／新增：…（可写「无」）
- **可读性维护任务**（独立评审者）：例「频率改为按设备型号配置」→ 能否指出「改哪里 / 哪些规则必须保留 / 跑哪个测试」
- **只能靠原作者讲解** ⇒ 登记命名 / 职责 / 耦合问题；否则写「可独立完成」

> 适用范围：实现票 `T01…`（**不含** W0 / 闭环门闩 / 测试一体化 / 联调 / 发布）。文档类 change 可在契约顶写整表 `> implement-trace N/A: <理由>`。机械核 = `verify.py implement-trace`（advisory；`--strict` 升 FAIL）。

## 3. T0N — …（按需增删）

（同上字段 + 三块；非实现票可省略三块）

## 4. 闭环门闩 ticket（跨 seam / 跨进程必填；可与末张票合并）

- **Title**: 主路径全链路签字 + 业务闭环 hop 取证
- **What it delivers**: 契约/AS 声明的闭环过线；`evidence/closed-loop.md` hop 表（WIRED/BROKEN）入台账
- **Blocked by**: 前置实现票
- **Status**: ready-for-agent
- **执行者**: `testing-integration`（闭环 hop 取证主责；实现者可草拟 hop，不得自判 WIRED 充 verified）
- **attempt**: 0
- **DoD 层**: L3（典型）
- **落地文件集**:
  - `openspec/changes/<name>/evidence/closed-loop.md`
- **Skills**: `business-closed-loop-check`（+ CodeGraph ensure/explore）
- **Acceptance criteria**:
  - [ ] AS「闭环门闩」verify 全绿
  - [ ] hop 证据表存在；结论 ∈ {WIRED, BROKEN, N/A}；主路径无未处理 BROKEN
  - [ ] `python3 scripts/verify.py closed-loop` PASS（或本票 N/A + 理由）
  - [ ] 可证伪证据（命令+输出）
  - [ ] Non-Goals 未误完成

> 无跨 seam：可省略本张独立票，但须在集成节写明「闭环 N/A」与理由。

## 5. 测试一体化票（实现票之后；可与末功能票后串行）

- **Title**: 测试一体化（L2/L3）
- **执行者**: `testing-integration`
- **DoD 层**: L2 或 L3
- **AS refs**: …
- **Acceptance criteria**:
  - [ ] 接口/边界用例已生成并执行（命令+输出）
  - [ ] UI 脚本：声明含 UI 则已跑或 `blocked`；否则 N/A+理由
  - [ ] 测试报告 + 缺陷清单入台账
  - [ ] **未**自填 `verified`
  - [ ] 故障推导：`test-strategy` §4′ 在信号触发（或高风险）时已齐；`verify.py fault-derivation` 绿（或适用 N/A+理由）
  - [ ] 反向验证：任一信号触发时 §4″ ≥1 行且结论为「抓住」（证据含命令+输出）；未触发可 N/A+理由

## 6. 联调回修（L2/L3 红时；可多轮，计入迭代）

- **Title**: 联调诊断回流
- **执行者**: `integration-diagnosis` → 回流 FE/BE
- **联调回修上限**: 3（可覆盖声明）
- **Acceptance criteria**:
  - [ ] workpad「联调迭代槽」已写诊断摘要 + 迭代号
  - [ ] 达上限则 `blocked` 或 `ACCEPT_WITH_RISKS`，禁止静默标绿

## 7. 发布校验票（仅声明发版时；否则整节 N/A）

- **Title**: 发布/冒烟校验
- **执行者**: `release-verification`
- **触发**: change/拆解/契约显式声明需要上线/发版
- **Acceptance criteria**:
  - [ ] 发布检查报告
  - [ ] 冒烟命令+输出（或工具不可用 → `blocked`）

## 8. 集成与验收

- [ ] W0 先于功能票完成（或 N/A + 理由）
- [ ] 闭环门闩入台账（或显式 N/A）
- [ ] Non-Goals 未误完成
- [ ] 边界类 R↔E 差集为空
- [ ] 每个高优先级 QAS 有 fitness check 或 N/A + 理由
- [ ] **Pass-state**：每张 done 票有命令+输出
- [ ] **Maker ≠ Checker**：未自填 verified
- [ ] **WIP=1**：至多一张 in-progress
- [ ] workpad 含**联调迭代槽**（表头：迭代 / 疑似端 / 诊断摘要 / 回流票 / 结果）

### Phase 4 习惯（注释）

同类 Standards/Spec/Architecture 问题累计可晋升为 lint/脚本/门禁；晋升可另开 change。


<!-- source: templates/requirement-trace.md (phase 1) -->
# Requirement Trace: <change-name>

**Change**: `<change-name>`
**用途**: 意图 → REQ → 设计/ADR/选型 → 任务 → AS/测试 → 证据 追溯。G2 核对意图映射与 REQ→设计/任务/AS；G3 核对 REQ→测试/证据（落点见下方）。

> **落点纪律（防 G2 drift）**：
> - G2 被审：`openspec/changes/{name}/requirement-trace.md`
> - G3 被审：`openspec/changes/{name}/evidence/requirement-trace.md`（Phase 3 更新测试/证据时只改 evidence 副本）
> 两份文件不得共用同一路径跨 G2/G3。

## 0. 意图 → 需求映射

> **G2 核对**：每个 `INT-*` 至少映射一个 REQ；每个 REQ 至少回溯一个 `INT-*`，或写 `N/A: <理由>`。
> 映射来源 = `clarify.md §0″ 意图理解卡`；不得只凭聊天上下文记忆。
> 机械核 = `python3 scripts/verify.py trace`（advisory；`--strict` 升 FAIL）。

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|--------|---------------------|--------|------|-------------|
| INT-1 | `<业务结果>` | REQ-1 | mapped | `clarify.md §0″` |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 | `design.md` §x / ADR-xxxx / `selection-matrix.md` §y | T01 | AS-R1-1 / T-R1-01 | `evidence/…` 或 —（G2 可暂空） | mapped |

> 状态 ∈ {open, mapped, verified, deferred, N/A}。N/A 须在证据列写理由。


<!-- source: templates/selection-matrix.md (phase 1) -->
# Selection Matrix: <change-name>

> 不适用时写：> N/A: <理由>；否则填表。

**Change**: `<change-name>`
**Owner**: `<role-or-person>`
**决策对象**: `<要选型的问题一句话>`

> 候选方案选型矩阵。评分列 A/B/C 对应 §2 候选；硬标准不满足 ⇒ 进入 Kill criteria。

## 0. 选型顺序（四步闸）

> **默认本地优先**。外查只在有缺口时发生，且每项外查必须回答「改变哪个选择」。  
> 非技术选型可整节 `> N/A: <理由>`，但 **②「沿用现状」判定仍须一句话**（可写在 N/A 理由内）。  
> 机械核 = `verify.py selection-order`（advisory；`--strict` 升 FAIL）。

| 步 | 动作 | 退出条件 | 本次证据（命令 / 路径 / 链接） | 缺口与去向 |
|----|------|----------|--------------------------------|------------|
| ① | 明确决定因素：每条约束能回答「什么情况下该方案一定不合格」 | 硬约束可判定不合格 | `<命令/路径>` | `<无 / 去向>` |
| ② | 查本地实现：依赖版本 / ADR / 同类模块 / 部署配置 / 实际调用 / 既有测试；至少「沿用现状」与「最小扩展」两候选，并判定是否满足硬约束 | 本地基线判定完成（有依赖≠适用） | `<命令/路径>` | `<无 / 触发③>` |
| ③ | 有缺口再外查：仅当 ② 不满足硬约束、本仓无可比实现、或结论取决于外部版本行为 | 未触发：写理由；触发：每项含「改变哪个选择」 | `<链接/摘录或 未触发:理由>` | `<无 / 改选指针>` |
| ④ | 最小实验定案：只验证最可能推翻推荐的假设；记录结果、接受的代价、改选条件 | 假设已验证或 Kill 非空 | `<命令/结果>` | `<改选条件>` |

## 1. 评价标准

> 权重为 1–5 整数；硬标准不参与加权，直接进 Kill criteria。

| 标准 | 来源（QAS/约束） | 权重 | 硬/软 | 说明 |
|------|------------------|------|-------|------|
| `<标准名>` | `<QAS 或约束引用>` | 4 | 硬 | `<如何打分>` |

## 2. 候选

| 候选 | 做法 | 优点 | 失败模式 | 运维成本 | 迁移成本 | 可逆性 |
|------|------|------|----------|----------|----------|--------|
| A | `<做法摘要>` | `<优点>` | `<主要失败模式>` | `<低/中/高>` | `<低/中/高>` | `<可逆/部分/难逆>` |
| B | `<做法摘要>` | `<优点>` | `<主要失败模式>` | `<低/中/高>` | `<低/中/高>` | `<可逆/部分/难逆>` |
| C | `<做法摘要>` | `<优点>` | `<主要失败模式>` | `<低/中/高>` | `<低/中/高>` | `<可逆/部分/难逆>` |

## 3. 加权评分

| 标准 | 权重 | A | B | C |
|------|------|---|---|---|
| `<标准名>` | 4 | 3 | 4 | 2 |
| **加权分** | — | `<A>` | `<B>` | `<C>` |

## 4. 敏感性

`<哪些权重或分数微调会改变赢家；若不会，写「不敏感 + 理由」>`

## 5. Kill criteria

`<任一硬标准不满足即淘汰的条件列表；无则写「无」>`

## 6. Spike（目标/方法/结果/结论）

- **目标**: `<要证伪或证实什么>`
- **方法**: `<探针、benchmark、原型>`
- **结果**: `<可复跑证据摘要或链接>`
- **结论**: `<推进 / 放弃 / 缩小范围>`

## 7. ADR（链接/决策/Consequences/Revisit Triggers）

- **链接**: `<docs/adr/NNNN-....md 或 无>`
- **决策**: `<选定候选与一句话理由>`
- **Consequences**: `<接受的代价与后续义务>`
- **Revisit Triggers**: `<何种信号出现时重开选型>`


<!-- source: templates/architecture-fitness.md (phase 1) -->
# Architecture Fitness: <change-name>

**Change**: `<change-name>`  
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。  
**分级**: 默认 advisory；`verify.py architecture-fitness --strict` 升 FAIL。

> 高优先级 QAS 的 fitness **必须**是「命令 + 阈值/断言」；禁止「人工对照 / 人工检查」冒充。  
> **禁止** `python3 -c "print(...)"` 占位；**禁止** QAS/Seam 命令自指 `verify.py architecture-fitness`。  
> 证据摘要须指向 `evidence/` / `PASS=` / 文件路径等可复跑落点，不得手写 `seam-ok` 类玩具串。  
> §1 架构约束与 §2–§4 同等校验（命令+频率）。  
> 命中 Seam/公共接口/跨进程：必须有 CodeGraph 命令 + 输出摘要，**或**兜底工具/命令（依赖分析/`rg`/既有 verify 子命令等）+ **实际输出**；无运行时 seam 写 **N/A + 理由**，禁止用 print 冒充。  
> 整表 N/A **仅当**本 change 无任何触发项；有触发则逐行 N/A 必须给理由。

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | `<约束>` | `<来源>` | `` `<命令>` `` | `<频率>` |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `` `<可执行命令>` `` | `<频率>；断言：…` | `<design § / evidence>` |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 | 是 / N/A | `` `codegraph …` `` 或 `` `<兜底命令>` `` | `<实际输出摘要>` | `<无触发时的理由>` |

> **外查触发依据** → `selection-matrix` §0 ③（不在此复制选型正文）。

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| ADR-NNNN | 是 / 否 / N/A | 有 / 无 | 有 / 无 | `<N/A 理由或冲突说明>` |

## 整表 N/A

- [ ] 本 change 适用整表 N/A  
- **理由**：`<仅当无高优 QAS、无 Seam 触发、无 ADR 引用时填写>`  
- **触发条件**：下次出现高优 QAS / Seam / ADR 引用时强制填表  


<!-- source: templates/test-strategy.md (phase 1) -->
# Test Strategy: <change-name>

**Change**: `<change-name>`
**Owner**: `<testing-integration 或指定人>`
**范围权威**: `<acceptance-samples / equivalence-inventory / contract>`

> 测试策略。层级用语与流水线 L1/L2/L3 一致；证据须可复跑。

## 1. 风险分层（高/中/低）与依据

| 风险项 | 层级 | 依据 |
|--------|------|------|
| `<风险描述>` | 高 | `<为何高/中/低>` |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 高 | L3 | `<为何需要端到端/联调>` |
| 中 | L2 | `<集成/契约级>` |
| 低 | L1 | `<单元/局部>` |

## 3. 功能测试范围

`<覆盖的能力/旅程/验收样本 ID；明确不测范围>`

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

| 类别 | 是否适用 | 范围与方法 |
|------|----------|------------|
| 性能 | `<是/否>` | `<预算与测法或 N/A>` |
| 安全 | `<是/否>` | `<威胁面与测法或 N/A>` |
| a11y | `<是/否>` | `<标准与测法或 N/A>` |
| 契约 | `<是/否>` | `<消费者/提供者契约或 N/A>` |
| 故障注入 | `<是/否>` | `<注入点与期望或 N/A>` |

## 4′. 结构性风险 → 用例 → 断言（故障推导）

> **触发规则**：只要实现路径出现多实例共享状态 / 跨进程 / 消息消费确认 / DB 写入+外部副作用 / 定时器与重试，即触发对应信号——**不看**需求是否写「分布式」。  
> **层次**：时间与状态转换 → L1 可控时钟；事务 / 唯一约束 / 重放 → L2 真实 DB/MQ；双实例 / 重启 / 链路中断 → L3 关键场景。  
> **断言**：必须可观察（最终状态、通知记录数、误报量、积压恢复时间）；禁止只断言「方法返回成功」；出现「线程刚好醒来」类表述 ⇒ 机判 FAIL。  
> 机械核 = `verify.py fault-derivation`（advisory；`--strict` 升 FAIL）。高风险或任一信号触发时本表必需；整节可 `> N/A: <理由>`（须说明无触发路径）。

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |
|---------|----------|------------------------------|------------|--------------------|---------------|-------------|------------|
| S1 | 时间边界（截止前 / 恰好 / 后） | `<触发证据或 未触发: 理由>` | `<用例名>` | `<可观察断言>` | L1 | `<可控时钟等>` | AS-… |
| S2 | 跨节点乱序（新会话先完成、旧事件后到） | `<…>` | `<…>` | `<…>` | L2 | `<…>` | AS-… |
| S3 | 重复投递与并发 | `<…>` | `<…>` | `<…>` | L2 | `<…>` | AS-… |
| S4 | 部分成功后崩溃 / 重放 | `<…>` | `<…>` | `<…>` | L2 | `<…>` | AS-… |
| S5 | 极端负载与恢复（积压） | `<…>` | `<…>` | `<…>` | L3 | `<…>` | AS-… |
| S6 | 依赖变慢或断连 | `<…>` | `<…>` | `<…>` | L3 | `<…>` | AS-… |
| S7 | 多实例共享状态 | `<…>` | `<…>` | `<…>` | L3 | `<…>` | AS-… |

## 4″. 反向验证

> 任一信号触发时 **≥1 行**；**结论必须为「抓住」**。用故意错误的实现证明测试有效（思路可借故障注入 / 可控时钟；**不**引入 Temporal）。

| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |
|------------------------|-----------------|-------------------------|------------------------|
| `<删保护 / 注错时钟 / …>` | `<用例 ID>` | `<命令 + 输出摘要或证据路径>` | 抓住 |

## 4‴. 分布式 / 并发场景推导（分布式信号命中时强制）

> **触发**：`risk-profile.md` 的 `concurrency-distributed` = 是，或需求出现消息 / 事件 / 异步 / 重试 / 幂等 / 多实例 / 网络分区 / 分区再均衡 / 故障恢复信号。
> **未触发** ⇒ `> N/A: <理由>`（须说明无触发路径）。
> 每个场景须有**可观察断言**（最终状态 / 记录数 / 积压恢复时间）并绑定 AS-id；禁止只写「验证成功」。
> 机械核 = `python3 scripts/verify.py fault-derivation`（advisory；`--strict` 升 FAIL）。

| 场景 ID | 场景 | 触发信号 / 证据 | 应推导用例 | 可观察断言 | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id | 状态 |
|---------|------|-----------------|------------|------------|---------------|-------------|------------|------|
| D1 | 重复投递 / 至少一次 | `<触发证据或 未触发: 理由>` | `<用例名>` | `<最终状态/计数>` | L2 | `<消息代理/注入点>` | AS-… | planned |
| D2 | 乱序 / 迟到事件 / 旧覆盖 | `<…>` | `<…>` | `<…>` | L2 | `<…>` | AS-… | planned |
| D3 | 重试 / 幂等 / 副作用去重 | `<…>` | `<…>` | `<…>` | L2 | `<…>` | AS-… | planned |
| D4 | 网络分区 / 断连 / 超时 | `<…>` | `<…>` | `<…>` | L3 | `<…>` | AS-… | planned |
| D5 | 分区再均衡 / 成员变更 / 多实例 | `<…>` | `<…>` | `<…>` | L3 | `<…>` | AS-… | planned |
| D6 | 多进程 / 多副本共享状态 | `<…>` | `<…>` | `<…>` | L3 | `<…>` | AS-… | planned |
| D7 | 故障恢复 / 重启 / 补偿 | `<…>` | `<…>` | `<…>` | L3 | `<…>` | AS-… | planned |

## 5. 覆盖率 / 变异 / 属性 / CI / flaky

### 5.1 覆盖率门槛
`<行/分支覆盖门槛；未设则写「无硬门槛 + 理由」；频率（每次 PR / 每晚 …）>`

### 5.2 变异测试
`<工具/命令/分数门槛/范围；未启用则 N/A + 理由>`

### 5.3 属性测试
`<不变量、用例数、工具；未启用则 N/A + 理由>`

### 5.4 CI
`<job 名、产物、通过状态如何取证；与 evidence/test-results 汇总字段对齐>`

### 5.5 flaky 策略
`<重试上限、隔离、quarantine、禁止静默忽略的规则>`

## 6. flaky 策略（摘要指针）

> 细节以 §5.5 为准；本节保留兼容旧模板读者。

`<同 §5.5 或写「见 §5.5」>`

## 7. 测试数据策略

`<构造方式、脱敏、生命周期、与环境的关系>`
