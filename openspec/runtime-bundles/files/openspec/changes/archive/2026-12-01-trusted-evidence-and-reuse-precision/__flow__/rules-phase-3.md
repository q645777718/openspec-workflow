# Resolved rule pack — phase 3（Phase 3 实现）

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
- AGENTS.md#刻意简化的可收割标记（Phase 3 纪律） → phase 3
- WORKFLOW.md#Phase 3: 实现 (Implementation) → phase 3
- docs/glossary.md#SDD 执行 harness（交付绑定） → phase 3
- docs/glossary.md#测试质量 → phase 3
- templates/execution-contract.md → phase 3
- templates/coverage-matrix.md → phase 3
- templates/task-graph.json → phase 3
- templates/task-review.md → phase 3
- templates/handoff.md → phase 3
- docs/ext/multi-agent-tasks.md → phase 3
- docs/ext/mechanical-constraints.md → phase 3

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


<!-- source: AGENTS.md :: 刻意简化的可收割标记（Phase 3 纪律） (phase 3) -->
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


<!-- source: WORKFLOW.md :: Phase 3: 实现 (Implementation) (phase 3) -->
## Phase 3: 实现 (Implementation)

**触发**: QC 通过

**Agent**: `engineering-frontend-developer`（前端切片）/ `engineering-backend-architect`（后端切片）
**支援**: `engineering-git-workflow-master`（提交规范，按需）+ `resolving-merge-conflicts`（冲突解决，按需）

**Skills**: `tdd` + `implement`

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段门禁 = `G3`（逐 ticket 推进：**phase timeout 180 min + per-ticket timeout 30 min**，可按 ticket 覆盖，见本文「门禁质量」节）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）
- **逐 ticket 的 reconcile**：每张 ticket 开工前都要对**其阻塞集内全部** ticket 的产出去 reconcile（防「改完 A 再改 B 时 A 被动过」）。**串行语义下的等价表述** = 对上一张的产出去 reconcile —— 本阶段**按 blocking edges 顺序逐张串行推进**（见下方「切片性质与派发判据」的串行条款）。

### 切片性质与派发判据（本阶段的内部路由）

本阶段涉及**两个**实现专家（前端切片 / 后端切片），故"派给谁"必须由判据决定，**不得**由派发时的自由裁量决定。

**判定锚 = 该 ticket 的落点文件集**（不是技术栈）：

- 判据 = 从契约的 `What it delivers` 中读出的**落点文件集**，逐张机械核对；
- 锚选"落点文件集"而非"技术栈"的理由：本流水线构建的变更中存在**纯规则 / 纯文档 / 纯脚本型** ticket（其落点不含任何前端或后端代码），技术栈锚在这类 ticket 上**直接退化**为不可判定；而"文件集"是既有实践**已经在用**的判据（契约的 blocking edges 即按文件不相交排布）。

**派发规则**：

1. 每张 ticket 的 `执行者` 字段取值 = 实现专家标识（前端 / 后端）**或** `—`；
2. `执行者 = —` 表示该 ticket **不落前端或后端代码** ⇒ 由**主 Agent 自身**执行，**不派发**给实现专家；
3. **双栈必拆票**：单张 ticket 的落点文件集同时含前端与后端代码路径 ⇒ **必须拆票**；**禁止**双派发、**禁止**为一张 ticket 指定两个执行者（"一次一个垂直切片"与"一次一个执行者"必须同时成立）；
4. `执行者` 字段未填或与落点文件集不符 ⇒ **该契约不完整**，不得据此派发（preflight 拦截）。

**串行条款（本阶段的派发形态）**：

- 本阶段**按 blocking edges 顺序逐张串行推进**；**并行派发在本流水线不被承认**；
- **任何产物（含契约）不得声明**某张 ticket"可并行"或"可与另一张并行"；
- **"落点文件集不相交"的用途收窄**：契约**应当**按文件集不相交来**排布 blocking edges 以降低耦合**，但该排布**不构成**并发派发的授权；
- 引入并发（含台账并发写纪律、"reconcile 对象"由"上一张"改为"阻塞集"）属**状态机语义变更**，须以单独的 change + 决策记录承接，**不得**由本阶段的实现自行放宽。

### 会话规程（SDD 执行 harness · 交付绑定）

> 来源：目标仓 change `harness-delivery-hardening`（2026-10-19）；增量 `sdd-spec-acceleration`。与产品运行时「Agent harness 护栏」无关。

- **WIP=1**：任意时刻至多一张 ticket `in-progress`；基线红禁止开新票。
- **开场基线**：派发前跑约定 verify；红则先修基线。
- **TDD RGR（有意覆盖上游 `tdd`）**：循环为 Red→Green→**Refactor**。上游技能「Refactoring is not part of the loop」被规则层覆盖（**不改**该文件字节）。实现开场**必须** Read `tdd` **与** companion `tdd-readability`（preflight 查后者存在）。构造参 ≥8 或测试 arrange ≥3 同域裸构造 → 台账 **advisory** 记录（不单独挡 G3）。
- **自愈门禁环**（每张 ticket，禁止跳步宣称 done）：
  1. 开场基线 verify
  2. 先写/改测试 → 预期红（测试名宜可追溯 `AS-<id>`）
  3. 写最小实现 → 预期绿
  4. **Refactor**：在测试保持绿时收口结构（合并参数、命名工厂、加深模块等）；禁止跳过本步宣称 done
  5. 跑契约 verify；失败则读输出（宜含 ERROR/WHY/FIX）→ 自修 → 再跑，直至绿；连续失败达预算 → `blocked` 升级人工（**禁止**静默放弃门禁）
  6. 「命令+输出」入 workpad，**并**在 `### Refactor 收口` 写入本票 `done(<自述>)` 或 `N/A(<理由>)` 后才可将票标 `done`
- **契约左移（端到端宽度 · 保留门禁深度）**：跨 FE·BE、HTTP/MQ/事件契约的 change，契约草案（design 契约节或等价）与 AS **同轮 human-ok** 之前，不得开实现票；测试压力（AS）可先于实现生成。单模块无跨端契约可 N/A + 理由。**条件强制**：跨端须接口契约；触及持久化须 DDL/迁移草案。
- **测试一体化**：实现票之后派发 `testing-integration`——生成并执行 L2/L3（适用时 UI）、报告与缺陷清单、识别联调阻塞点；**不得**自填 `verified`。L1 主路径仍归实现者 TDD。
- **联调回修环**：L2/L3 verify 失败时，派发 `integration-diagnosis`（与 `testing-reality-checker` 分流）；workpad 须写诊断摘要（疑似端：契约 / 后端 / 前端 / 环境）与**迭代计数**；回流对应票修复；**默认最大迭代 3**（可在契约声明覆盖）；达上限 → `blocked` 或人工 `ACCEPT_WITH_RISKS`（风险入台账），**禁止**无限空转或静默标绿。
- **可选发布校验票**：仅当 change 声明需要上线/发版时，契约末增加「发布/冒烟校验」票并由 `release-verification` 执行（仍服从闭环门闩与 HITL）；不声明则 N/A，不新增默认 Phase。
- **Pass-state gating**：`done` / AC 勾选前须有「命令+输出」入台账（或等价 evidence）；无证据不得改完成态。
- **Maker ≠ Checker**：实现者与测试一体化均不得自填 `verified` / 自称 G3 `pass`。
- **角色锁**：实现中**禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。
- **双输入开工**：ticket 无 `AS refs` 不得标 `in-progress`。
- **干净交接**：结束时台账含证据指针、风险、下一步命令；宜含 `resume:` 三行（`phase` / `waiting-for` / `next-cmd`）。
- **三层终止 DoD**：跨进程/MQ/UI 须声明 L1/L2/L3，禁止仅 L1 宣称完成。
- **闭环门闩**：跨 seam change 须有主路径全链路验收项；G3 前过线。加载 `business-closed-loop-check`：对 IX/AS hop 用 CodeGraph 逐跳取证，写入 `evidence/closed-loop.md`（或 AS 等价表）；结论 ∈ {WIRED, BROKEN, N/A}；主路径未处理 `BROKEN` ⇒ 不得过线。跑 `python3 scripts/verify.py closed-loop` 作形状核对。
- **失败信息前瞻**：新/改 verify 宜含 ERROR/WHY/FIX。
- **Review 晋升**：Phase4 同类问题可晋升为可执行检查（另 change 落地）。
- **实现票三动作**（改前读路径 → 改中走真实入口 → 改后验可用验可读）：每张实现票（T01…，不含 W0/闭环/测试一体化/联调/发布）三块必填；文档类 change 可整表 `implement-trace N/A`。退出条件：三块非空且形状合规。机械核 = `python3 scripts/verify.py implement-trace`（advisory；真实性属语义审查）。**禁止**改上游 `implement` 技能字节。
- **G3 自检**：WIP / 基线 / 证据 / 双向·边界类 / 可证伪 / 独立判定 / 交接 / 三动作齐备（advisory）。
- **模板**：目标仓可复制 `templates/` 下 design（含 §0 S1–S5）、acceptance-samples、execution-contract、**requirements-decomposition**、**qc-report**。

### 执行步骤

```
⓪ **取测试来源**：加载本 change 的 **验收样本集** —— 它是测试的**来源**（每条样本含具体输入、预期与所对应的判据 ID；宜含 **verify** 命令列）。实现者**据此**写测试代码，**不自行发明断言**；样本未覆盖的判据 ⇒ 走 `blocked` 上报或按契约的 `returned` 回流，**不得**自行补造。
   ├─ **按边界类覆盖**：对每个**适用**的边界类产出样本与测试（清单与义务见 `test-quality` R1/R2；不适用类须声明理由）
   └─ **可证伪证据**：每条边界类测试须「种入缺陷 → 变红 → 回滚」并留「命令 + 输出」（见 `test-quality` R3；单侧证据不算满足）
① 加载 `tdd` **与** `tdd-readability` — seam-first + 可读性纪律：
   ├─ 确认 seam 位置（与 Phase 1 一致）
   ├─ 先写失败测试（red）
   ├─ 写刚好够的代码让它通过（green）
   ├─ **Refactor**（必做；覆盖上游「loop 内不做 Refactor」）
   └─ 一次一个垂直切片（非水平切片）

   测试纪律：
   ├─ 禁止循环断言（expect(add(a,b)).toBe(a+b)）
   ├─ 禁止水平切片（先写所有测试再实现）
   ├─ 禁止测试私有方法
   ├─ 禁止测实现细节
   ├─ 通过 seam（public interface）测试
   └─ 测试数据优先 Factory / Builder / Object Mother（见 `tdd-readability`）

② implement — 按 tickets 依赖序集成构建（tracer-bullet 逐张推进）
③ 定期跑 typecheck，最后跑全量测试
④ 提交到当前分支（遵循约定式提交，必要时 @engineering-git-workflow-master；遇 merge/rebase 冲突加载 resolving-merge-conflicts）
⑤ attempt 注入（依 ticket 的 `attempt` 字段与返工模式决定 prompt 语义）：
   ├─ attempt = 1（或推倒重来后归 1）⇒ 首次 kickoff：按契约从零实现
   └─ attempt > 1 且模式 = 微调回流 ⇒ 续做：prompt 必须显式写"从当前状态续做，不要重做已完成的调查"
```

### 产出
- 实现代码
- 测试代码
- 提交记录
- 台账 `### Refactor 收口` 行

### 边界
- ✅ 只按 contract 实现；TDD red→green→**refactor** 不可跳步
- ❌ 不扩大 scope；不测私有方法；不做审查（那是 Phase 4 的事）；**不改**上游 `tdd` 技能字节

### 刻意简化的标记（实现时必做）

- 刻意的临时简化（全局锁、平方级扫描、朴素启发式等）**必须**在同一行注释里**成对**留下两个键：`ceiling:`（这个简化在哪里失效）与 `upgrade:`（什么信号出现时应当升级）；口径见 [`AGENTS.md`](AGENTS.md) 的「刻意简化的可收割标记」节。
- **只有 `ceiling:` 而无 `upgrade:` 的行视为腐烂**，收割时单独标出，**不得**与合规行混同。
- **收尾时执行一次收割检索**（跳过依赖目录与构建产物），把「**合规行数 / 缺 `upgrade` 行数**」记入台账进度条目；供 Phase 4 复核。
- **作用域**：本纪律作用于**目标项目**的实现产物，不影响本规则集自身。

### 审查意见表态（Phase 4 退回后必做）

Phase 4 的**每条**意见（含 inline 意见）必须在此**三选一表态**：`accept` / `clarify` / `justified pushback`。

- **改代码之前先声明**所采取的模式：表态必须在**任何修复动作之前**落盘，禁止"先改一部分再声称已修复"；
- 表态记录落在**台账进度条目**（字段：`ticket` + `attempt` + 意见编号 + 表态 + 理由），**不另发文件**；
- **未表态的意见视为未处理** ⇒ Phase 4 复审**不通过**；
- 本角色**无权改判**返工模式，只能记录异议；异议若源于信息缺失且阻塞验收则走 `blocked`。

### 进入下一阶段条件
- [ ] 全部测试通过（green）
- [ ] 测试通过 seam 验证外部行为
- [ ] 无测试污染（实现耦合、循环断言、水平切片）
- [ ] **边界类覆盖差集为空**（每个适用边界类均有样本；不适用类已声明理由）
- [ ] **可证伪证据存在**（每条边界类测试附「命令 + 输出」）
- [ ] **构成深度 deep 证据形状** —— 分级 **fatal**（依据 `implementation-depth` R4/R6）；`python3 scripts/verify.py constituent-depth` PASS（deep 证据非纯占位）
- [ ] 已提交
- [ ] **Pass-state / WIP=1 / 交接**：每张 done 票有命令+输出；无多开 in-progress；台账含下一步
- [ ] **闭环门闩**（跨 seam）：主路径全链路过线 + hop 证据表无未处理 BROKEN；或显式 N/A + 理由；`verify.py closed-loop` PASS（适用时）
- [ ] **Refactor 收口行形状** —— 分级 **fatal**（依据 `tdd-loop-readability` / `gate-quality`）：每个已完成实现票有合规 `done(自述)` 或 `N/A(理由)`；`python3 scripts/verify.py refactor-log` PASS
- [ ] **能力补全 · coverage（fatal）**：活动 change **须**在证据角色目录（或 change 根）产出覆盖矩阵；运行 `python3 scripts/verify.py coverage`，结论须 **PASS**；**FAIL ⇒ 阻断 G3**。in-progress/reviewed 起，`presence` 要求 coverage；不适用须 `> N/A: 理由`。依据 `capability-completeness` R4/R7。覆盖证明走证据角色目录（已在 G3 `evidence/**` 并集内），不另改 G3 静态 paths。passing 行证据不得含「（示例）」占位，且须能追到 `evidence/test-results.md` 测试 ID。
- [ ] **测试执行证据 · test-evidence（advisory）**：运行 `python3 scripts/verify.py test-evidence`（可选 `--strict`）；核对 test-results 汇总、passing↔明细、G3 下 P0 非全 planned、gap 的 owner+处置。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `test-effectiveness-and-readability`。
- [ ] **质量度量 · quality-metrics（advisory）**：运行 `python3 scripts/verify.py quality-metrics`（可选 `--strict`）；核对固定度量行与命令/频率/结果或 N/A。默认 ADVISORY；`--strict` 升 FAIL。审查报告须引用质量度量节。依据 `test-effectiveness-and-readability`。
- [ ] **实现票三动作 · implement-trace（advisory）**：运行 `python3 scripts/verify.py implement-trace`（可选 `--strict`）；核对实现票改前/改中/改后三块形状。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。真实性属语义审查。依据 `implementation-handoff-actions`。
- [ ] **故障推导表存在（信号触发或高风险时）且反向验证 ≥1** —— 分级 **fatal 形状**（依据 `topology-fault-derivation`）：`test-strategy` §4′ 七信号齐（或合法 N/A）；触发时 §4″ ≥1 且结论为「抓住」。机械核 = `python3 scripts/verify.py fault-derivation`（子命令本身 advisory；`--strict` 升 FAIL）。不重复定义 10 类边界。
- [ ] **写入基准哈希**（门禁 G3：被审产物集 = 规约集 + 契约 + 实现产物集〔契约落地清单去重〕+ 证据角色目录；**不含**整份台账 workpad；由**主 Agent** 写入台账「门禁记录」行）—— **缺此项（基准哈希，以及 `pass` 时的 `verified = true`）即该门禁不成立**

---

### 人工决策门禁（统一决策体系 · 全阶段适用）

**适用范围**：`templates/decision-matrix.json` 中 L2/L3 的决策，以及任务/专家显式声明的 `decision_types`。L1（普通实现细节）不弹窗。

**强制调用链**（不得只在独立模块实现）：

专家发现核心决策 → `DecisionPolicy` 判级 → `DecisionBroker` 持久化请求与 challenge → 宿主适配器写交互信封 → 宿主执行原生交互（ZCode `AskUserQuestion` / Cline `ask_followup_question` / 其他宿主结构化聊天或终端）→ 真实用户答复经 `decision_ctl.py respond` 写回（须回显 challenge；`native-tool`/`host-bridge` 须带 host-session）→ `DecisionGate` 重校验（状态 / 信任来源 / 适配器一致性 / L3 哈希绑定 / 过期 / 输入与门禁漂移）→ 恢复任务。

**命令入口**：

- `python3 scripts/decision_ctl.py init --change-dir <dir> [--applicable 3:budget_increase]`
- `python3 scripts/decision_ctl.py probe|status|request|respond|verify|resume-check ...`
- `python3 scripts/workflow_ctl.py decision ...`（主控制器透传，不另建第二套）
- 机械核：`python3 scripts/verify.py decision`（默认 advisory；`--strict` 升 FAIL）

**统一请求协议**：至少含 `decision_id / run_id / change_id / phase / task_id / expert_role / decision_type / decision_level / title / question / options / recommended_option / recommendation_reason / tradeoffs / risks / evidence_refs / affected_tasks / input_hash / gate_hash / status`。推荐方案**不得**自动成为审批结果。

**宿主能力等级**：`H3` 原生结构化弹窗、`H2` 原生交互提问、`H1` 结构化聊天或终端确认、`H0` 无可靠人工通道。优先用最高等级；H2/H3 不可用时允许**显式降级**到真实人工通道；H0 必须阻塞；**禁止**把 CLI 输出、Markdown 文本或审批 JSON 冒充原生弹窗，**禁止**虚构工具名。

**接线点（必须真实生效）**：`workflow_run.execute`（模型调用前强制检查；worker 返回 `DECISION_REQUIRED` 时持久化并阻塞）、`workflow_ctl run/resume`、`flow_gate phase/dispatch/task-done/done`、`runtime/cline/worker.mjs` 的 `request_decision` 工具。宿主交互本身由宿主模型执行；Python 子进程不假装能打开宿主 UI。

**禁止**：Agent 代填/代批、无响应视为同意、跨任务复用审批、哈希漂移后沿用旧审批、宿主切换导致提权、CLI/DAG/恢复入口绕过。


<!-- source: docs/glossary.md :: SDD 执行 harness（交付绑定） (phase 3) -->
## SDD 执行 harness（交付绑定）

> 开发流水线钉死交付的纪律；**不是**产品运行时的 Agent 超时/Tool 轮次护栏。

**SDD 执行 harness**:
Pass-state gating、WIP=1、三层终止 DoD、开场基线、干净交接、Maker ≠ Checker 等执行侧纪律的合称。
_Avoid_: 与产品 Agent harness 混称、平行 feature_list 真相源

**Pass-state gating**:
ticket `done` / AC 勾选前须有验证「命令+输出」入台账；无证据不得改完成态。
_Avoid_: 口头完成

**RGR（本流水线）**:
Phase 3 测试驱动循环 = Red → Green → **Refactor**；规则层有意覆盖上游 `tdd` 技能「Refactoring is not part of the loop」类表述；**不**改该技能文件字节。
_Avoid_: 把 Refactor 推迟到只审不修的 Phase 4、改上游技能正文消冲突

**Refactor 收口行**:
台账固定节「Refactor 收口」中，每个已完成实现 ticket 的一行：`done(<最短自述>)` 或 `N/A(<理由>)`；空自述非法；G3 fatal 形状；机械核 = 校验器 `refactor-log`。
_Avoid_: 口头说做过重构、空 `done`、用构造参数个数冒充本行

**TDD 可读性 companion**:
本仓自建技能 `tdd-readability`：重申 RGR、构造/Fixture 软预算与正反例、查阅 `codebase-design`；Phase 3 与 `tdd` 并联必读；**非** pinned 斜杠。
_Avoid_: 替代 `tdd`、挂入 pinned 清单

**闭环门闩**:
跨 seam 的主路径全链路验收项；G3 前必过；须附 **闭环 hop 证据**（WIRED/BROKEN/N/A）；局部单测绿 ≠ 产品交付。
_Avoid_: 仅单元绿即交付、只写一句话无 hop 表、两边模块存在即宣称闭环

**业务闭环检测**:
Phase 3 对已声明业务边（IX/AS hop）用 CodeGraph 逐跳取证，判定 WIRED/BROKEN/N/A 的纪律与技能；心智为 Existence ≠ Integration。
_Avoid_: 全仓自动发现业务流、用 grep 冒充结构问答、实现者自判 WIRED 充 verified

**WIRED**:
闭环 hop 结论：已用可复跑 CodeGraph（或合法降级 CLI）证据证明声明边存在调用/触发关系。
_Avoid_: 已接线、模块都在、推测可达

**BROKEN**:
闭环 hop 结论：声明边在结构证据上不成立或不可证明；未 `ACCEPT_WITH_RISKS` 前不得过闭环门闩。
_Avoid_: 失败、缺口（无 hop 结论语义）

**三层终止 DoD**:
L1 静态 → L2 集成/启动 → L3 跨组件全链路；跨组件以声明最高层为准。
_Avoid_: 测试金字塔（相关但非本门闩名）

**WIP=1**:
同时至多一张 `in-progress`；基线红禁开新票。
_Avoid_: 多票并行开工

**改前读路径**:
实现票开工前必填块：CodeGraph（或 N/A+理由）摘要入口/调用者/状态写入/相邻测试；复用实现 `path:line`（或 N/A）；静态图盲区补证命令。
_Avoid_: 只贴图谱截图无摘要、有类名无复用行号、把 W0/闭环票也强制写本块

**真实入口**:
实现票「改中」纪律：从调用方写失败用例并留红输出指针；实现后各跑正常/失败各一次；改接口/状态须有消费者或持久化核对。
_Avoid_: 只跑实现者自测绿灯、无红证据宣称 TDD

**可读性维护任务**:
实现票「改后」由独立评审者执行的短任务（例：改一处配置口径），检验能否指出改哪里/保留哪些规则/跑哪个测试；只能靠原作者讲解 ⇒ 登记命名/职责/耦合债。
_Avoid_: 作者自测「我觉得可读」、用 Code Review 结论冒充本任务

**Command 式动态派发**:
规则层语义：主 Agent 按声明式派发表，为支援角色与跨阶段回流选择下一专家并写入台账；借鉴外部图编排中「状态更新 + 下一跳」的形态，**不**引入外部图运行时，**不**放宽串行派发与 WIP=1，**不**改阶段主责静态路由。
_Avoid_: LangGraph 运行时、Send 并行 fan-out、自由发明清单外专家、把阶段主责改成运行时选举

**派发表**:
声明式「事件/状态 → 候选专家 + 触发判据 + 优先级」表。触发语义权威在规则文档；机器可读行在配置清单；匹配与写台账步骤在执行文档。表外不得派。
_Avoid_: 与旧「按需」表双份正文、Routing Rules 全文复制进本表

**下一跳 Command**:
主 Agent 独占发出的一次派发决策记录，须含目标专家、命中的派发表行标识、触发事件（或等价状态摘要）。子专家不得自行改路由；多命中时仅最高优先级一条生效，其余登记待派轨道。
_Avoid_: 子专家自路由、无 row-id 的口头派发、并行同时派多个生效 Command

**Maker ≠ Checker**:
实现者不得自填 `verified` 或自称 G3 `pass`。
_Avoid_: 自评完成

**填写步 stale（渐进承诺）**:
design §0 S1–S5 中，上游步骤修改后下游步骤的失效标记；带 `stale` 的产物不得进入 G2。
_Avoid_: 草稿、过期（表述过泛）

**ACCEPT_WITH_RISKS**:
人工显式带债放行的 HITL 载荷；必须附风险表并写入 workpad「已知风险」；禁止 Agent 自判超次放行。
_Avoid_: 强制放行、max_revisions 静默通过

**类型化 HITL**:
仅认 `APPROVED` / `REVISE`+文档 / `ACCEPT_WITH_RISKS`+风险表 / `BLOCKED`+三段 brief。
_Avoid_: 自由散文当作唯一放行信号

**自愈门禁环**:
Phase 3 每张 ticket 的固定循环：基线 → 红测 → 绿码 → verify → evidence → done；失败读输出自修；连续失败可 `blocked`。
_Avoid_: 写完再测、口头绿

**resume 断点**:
workpad 中建议的三行续跑提示：`phase` / `waiting-for` / `next-cmd`；对话崩溃后续跑依据，不是第二状态源。
_Avoid_: LangGraph thread_id（本流水线不采用）

**Scratch → Promote**:
设计 HITL 确认前在 scratch/worktree 细化；确认后再写入 `openspec/changes/`。
_Avoid_: 半截 change 长期占目录

**契约左移**:
跨端/跨进程契约 change 在实现票之前完成契约草案与 AS（可驱动测试）；测试压力可先于实现生成。
_Avoid_: 先写完前后端再补契约

**联调回修环**:
L2/L3 失败 → 诊断摘要 → 回流修复 → 再验；有最大迭代；达上限 blocked 或 ACCEPT_WITH_RISKS。
_Avoid_: 无限自动重修、静默标绿

**需求拆解**:
Phase 0 出口的独立产物：业务点拆解、跨能力业务交互（或合法无联动声明）、接口清单、业务约束、风险点；缺则不得进入 propose。
_Avoid_: 仅靠口头对齐、无成文拆解进 Phase 1

**跨能力业务交互**:
需求拆解中的强制段：用 WHEN（源事件/条件）→ THEN（目标动作）记录能力/系统之间的业务触发关系（Policy 链）；与「接口清单」（只声明接口存在性）分工。形状核对 fatal；语义正确性靠访谈与需求对抗，不作机械 fatal。
_Avoid_: 业务联动、跨模块调用清单、把两个并列业务点当成已交互、用接口行冒充 Policy

**无跨能力联动**:
需求拆解中对「跨能力业务交互」表为空的合法出口：显式勾选并写理由（单能力，或已确认彼此无触发关系）。多能力却既无交互行又无本声明 ⇒ 拆解形状不成立。

**人读摘要（human-brief）**:
change 根目录的 Markdown 扫读视图（问题→决策→不做→验收一句话→任务依赖概览）。**非**行为权威；权威仍在规约集与契约。Phase 1 与 design 同轮出口；G2 对其**形状**做 fatal 核对，文笔最多 advisory。
_Avoid_: 第二份墙文、用人读摘要偷换 spec、把「写得好不好」设为门禁

**模板扫读节**:
`proposal` / `design` / `tasks` 模板开头的轻量摘要表，使人打开权威稿时也能基本读懂。不得删除该节标题。
_Avoid_: 把扫读节写成完整第二正文
_Avoid_: 默示无交互、空白表却宣称对齐完成

**需求源多模输入**:
Phase 0 需求源可任选或组合：仓库路径（A）、会话/issue 归档（B）、外部系统拉取（C）；对齐记录须声明本轮模式。
_Avoid_: 未声明来源却宣称已读 PRD

**测试一体化**:
Phase 3 实现票之后的质量角色：生成并执行 L2/L3（接口/边界/适用时 UI），产出报告与缺陷清单、识别联调阻塞点；不得自填独立验证位；L1 主路径仍归实现者 TDD。
_Avoid_: 把 code-review 当成测试执行；测试角色自称 G3 pass

**联调诊断**:
L2/L3 联调失败时的诊断角色：定位契约错配/参数错误，产出问题清单与修复建议并回流 FE/BE，计入联调回修迭代。
_Avoid_: 与现实检验（已实现行为缺陷）混用触发条件

**发布校验**:
仅当 change/拆解/契约声明需要上线/发版时触发：检查报告与冒烟；否则 N/A。
_Avoid_: 每个库内 change 默认跑发版检查；把审查阶段改成测试执行


<!-- source: docs/glossary.md :: 测试质量 (phase 3) -->
## 测试质量

**边界类**:
目标项目验收样本与测试必须覆盖的**极端场景类别**；本流水线的清单固定为 **10 类**（空与缺失 / 边界值 / 越界与超限 / 非法与畸形 / 重复与乱序 / 失败注入 / 并发与幂等 / 清洁上下文 / 耦合链路 / 量级阶梯），是极端场景类目的**唯一权威落点**（权威正文 = `test-quality` 规约 R1；此处列举仅作词汇表导航，增删类目仍只改该规约）。
类目增删须以独立 change 修改 `test-quality` capability；其余位置一律**引用类目 ID，不复制类名列表**。
_Avoid_: 边界情况（表述过泛）、例子、测试用例、用「并发与幂等」冒充「量级阶梯」、用首窗口绿冒充「清洁上下文」

**清洁上下文**:
同一断言在零前置输入污染的第二进程 / 会话 / 窗口重放仍须成立；用于揭穿共享夹具、缓存与窗口污染造成的假绿。属边界类之一（见 `test-quality` R1）。
_Avoid_: 只换输入不换上下文、共享 dev session 复测

**耦合链路**:
设计声明的跨资源依赖（存储↔中间件、A↔B 链路）须有一侧失败/延迟时可观测后果的样本，禁止单侧 mock 假绿。属边界类之一。
_Avoid_: 只测本服务 happy path、用进程内假对象代替双侧契约

**量级阶梯**:
对声明了标称并发/容量 N 的 seam，至少验证 N 与 k·N（k≥2）两档，或显式外推到独立负载票；不得以小 N 冒充容量已测。属边界类之一；与「并发与幂等」（正确性）分工，不可互替。
_Avoid_: 只写「并发 2 次通过」、把压测平台义务塞进单元层却不写外推

**等价类/组合清单**:
Phase 1 在写验收样本前产出的维度×分区表；每条样本须映射行 ID，未覆盖须推迟+触发条件。权威义务见 `acceptance-coverage-completeness`。
_Avoid_: 直接写样本再补表、用边界类勾选表冒充等价类清单

**缺口攻击清单**:
验收对抗者只读对照后列出的完备度缺口；每条含描述、high/low、依据、建议关闭动作。
_Avoid_: 由样本作者自攻自改、无严重度的吐槽列表

**漏测探针活库**:
目标项目仓内可版本管理的「曾漏测/探针」条目集；活动 change 须勾选相关条或 N/A+理由。
_Avoid_: 只放在聊天记录、绑定某云 SaaS 才算活库

**样本密度下限**:
期望条数 = 2×判据数 + 适用边界类覆盖条数 + 对外错误码/失败模式数；G2 **advisory** 记录对照，不足不单独 fatal。
_Avoid_: 一律 ≥100 KPI、用注水重复样本凑数冒充完备

**极端场景**:
验收样本中**针对边界类**构造的输入与预期 —— 与「反例演练」「双向样本」的**目的不同**：后两者校准的是**判据本身**，极端场景覆盖的是**目标项目的实现**。
本流水线对极端场景施加**覆盖义务**：每个新增/修改的 seam 按**适用**边界类成组覆盖，判据形态 = **R↔E 差集为空**（依 `test-quality` R2）。
_Avoid_: 边界测试（与"双向样本"混用）、edge case（未经定义的同义词）

**可证伪证据（测试）**:
证明一条边界类测试**能失败**的证据：种入针对性缺陷（或移除针对性保护）→ 观察该测试**变红** → 回滚；证据形态 = **命令 + 实际输出**。
只证明"测试能通过"**不算满足**（单侧证据）—— 与判据的双向样本纪律**同源**（`gate-quality` R7）。
_Avoid_: 覆盖率、已确认覆盖、测试通过截图

**故障推导表**:
`test-strategy` §4′：由实现路径上的识别信号（S1–S7）推导应有用例、可观察断言、层次与 AS-id；触发不依赖需求是否写「分布式」。
_Avoid_: 只写「考虑分布式」、跳过未触发理由、用方法返回成功冒充断言

**反向验证（测试）**:
`test-strategy` §4″：故意错误的实现 → 预期失败的用例 → 命令+输出 → 结论必须为「抓住」；证明故障用例真能红。
_Avoid_: 结论写「未抓住」却标绿、无命令输出的口头抓住

**识别信号**:
故障推导固定七类入口（时间边界 / 跨节点乱序 / 重复投递与并发 / 部分成功后崩溃重放 / 极端负载与恢复 / 依赖变慢或断连 / 多实例共享状态）；出现对应实现路径即触发。
_Avoid_: 自造第八信号冒充完备、用需求关键词代替实现路径证据


<!-- source: templates/execution-contract.md (phase 3) -->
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


<!-- source: templates/coverage-matrix.md (phase 3) -->
# Coverage Matrix: <change-name>

> 不适用时写：> N/A: <理由>；否则填表。

**Change**: `<change-name>`
**Owner**: `<testing-integration 或指定人>`
**落点提示**: 若需进入 G3 核验绑定，将填好的矩阵放在活动 change 的 `evidence/coverage-matrix.md`。

> 需求 ↔ 等价类/边界 ↔ 测试 ↔ 证据。状态建议：`planned` | `wired` | `passing` | `gap`。
> **纪律**：`passing` 行的证据不得含「（示例）」占位；测试 ID **必须**能在同 change 的 `evidence/test-results.md` 明细中找到且结果为 pass/通过。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| `<REQ-1>` | `<等价类名>` | `<边界或负样本描述>` | `<T-001>` | L1 | `<command>` → `<关键输出摘要>` | planned |


<!-- source: templates/task-graph.json (phase 3) -->
{
  "_comment": "复制到 openspec/changes/<change>/task-graph.json 并改写。字段权威 = openspec/ext/task-graph.schema.json；校验 = python3 scripts/task_graph.py validate --file <this> --workpad <workpad>. 唯一状态源仍是 workpad，本文件不得成为第二状态源。",
  "version": 1,
  "change": "<change-name>",
  "authority": "workpad",
  "collaboration": {
    "mode": "serial",
    "rationale": "默认串行：任务之间存在共享文件或强依赖，无法证明写集不重叠。",
    "platform_supports_parallel": false
  },
  "integration_review": {
    "reviewer": "<reviewer-slug>",
    "verdict": "not_evaluated",
    "scope": ["T01"],
    "cross_task_checks": ["跨任务接口一致", "共享状态无重复实现", "契约兼容", "完整测试结果"],
    "findings": [],
    "basis": "任务尚未全部完成，暂未执行整体审查。",
    "not_evaluated_reason": "等待任务完成"
  },
  "tasks": [
    {
      "task_id": "T01",
      "title": "<短标题>",
      "goal": "<这张票要交付什么>",
      "scope": "<范围内 / 范围外>",
      "inputs": [
        {"artifact": "openspec/changes/<change>/execution-contract.md", "version": "revision:<12-hex>"}
      ],
      "outputs": ["<实现文件或证据路径>"],
      "acceptance": ["<可判定的验收条件>"],
      "owner": "engineering-backend-architect",
      "depends_on": [],
      "write_set": ["src/<module>/", "tests/<module>/"],
      "test_command": "python3 -m unittest discover -s tests -p 'test_*.py'",
      "expected_evidence": ["openspec/changes/<change>/evidence/T01-test-results.md"],
      "collaboration": "serial",
      "status": "pending",
      "status_log": [
        {"at": "2026-11-24T21:30:00Z", "from": "", "to": "pending", "reason": "任务创建"}
      ]
    }
  ]
}


<!-- source: templates/task-review.md (phase 3) -->
# Task Review: <task-id>

**Task**: `<T01>`
**Reviewer**: `<slug>`（必须 ≠ 实现者；除非另有显式修复票）
**实现者**: `<slug>`
**实际 diff**: `<命令，例如 git diff <base>..<head> -- <write-set>>`
**diff sha256**: `<40/64 hex>` / `NOT EVALUATED: <理由>`
**被审产物集**: `<文件清单>`
**测试证据**: `<evidence/T01-test-results.md>`

> 事实来源：必须读取**实际 diff** 与**对应测试输出**；不得只读实现者摘要。
> 审查资源不可用 ⇒ 写 `NOT EVALUATED + 理由`，不得写成 `pass`。

## 1. 规格符合性（Spec）

| 检查 | 结论 | 证据 |
|------|------|------|
| 需求 ↔ 设计 ↔ 任务 ↔ 实现一致 | `<pass / return / not_evaluated>` | `<spec 行 / diff 行>` |
| 未覆盖要求 | `<逐条列出或 无>` | `<...>` |
| 范围蔓延（Scope creep） | `<逐条列出或 无>` | `<...>` |

### findings

| id | 严重度 | 位置 | 状态 | 说明 |
|----|--------|------|------|------|
| F-S1 | `<P0/P1/P2/P3>` | `<file:line>` | `<open/fixed/waived>` | `<...>` |

## 2. 代码质量（Quality）

| 检查 | 结论 | 证据 |
|------|------|------|
| 可读性 / 命名 / 结构 | `<pass / return / not_evaluated>` | `<diff 行>` |
| 边界处理 / 错误路径 | `<...>` | `<...>` |
| 测试有效性（非占位断言） | `<...>` | `<测试文件行>` |
| 安全 / 维护风险 | `<...>` | `<...>` |

### findings

| id | 严重度 | 位置 | 状态 | 说明 |
|----|--------|------|------|------|
| F-Q1 | `<P0/P1/P2/P3>` | `<file:line>` | `<open/fixed/waived>` | `<...>` |

## 3. 结论

**Spec 轴**: `<pass / return / not_evaluated>`
**Quality 轴**: `<pass / return / not_evaluated>`
**总体**: `<pass / return / not_evaluated>`
**修复验证**: `<针对修复 diff 的范围化复审结果；无修复写 N/A + 理由>`

## 4. 本轴未覆盖

- `<不由本轴判定的问题类别 + 应走通道>`


<!-- source: templates/handoff.md (phase 3) -->
# Handoff: <task-id>

> 干净交接：下一个 Agent（或下一次 resume）只读本文件即可继续。**不是总结文件**；状态仍写回 workpad。
> 形状核对 = `python3 scripts/task_graph.py handoff --file <this>`。

**Task**: `<T01>`
**From**: `<slug>`
**To**: `<slug 或 next-agent>`
**协作模式**: `<serial / read_only_parallel / isolated_parallel>`
**输入版本**: `<artifact>@<sha256:...|revision:...>`（每个输入一行）

## 1. 已完成

- `<改了什么；对应 diff 范围>`

## 2. 修改文件

- `<file:line 或目录；来自 write_set>`

## 3. 测试命令与结果

```text
$ <command>
<关键输出>
exit=0
```

## 4. 未决项

- 无
> 或逐条：`- <未决项> — owner: <slug> — 到期: <时间/条件>`

## 5. 阻塞项

- 无
> 或逐条：`- <缺什么> — 为什么阻塞验收 — 需要人做什么具体动作`

## 6. 下一步

- `<下一张票 / 复审范围 / 需要读的文件>`

## 7. 产物位置

- 证据：`<evidence/...>`
- 评审：`<task-review 文件>`
- 任务图：`<task-graph.json>`


<!-- source: docs/ext/multi-agent-tasks.md (phase 3) -->
# 多 Agent 任务图与协作闭环

**目标**：把"任务拆分"从散文变成可机器检查的图：字段、依赖、写集、状态、评审、交接都有落点。
**唯一状态源仍是 workpad**；任务图是计划/协作记录，不是第二状态源。
字段声明 = [`openspec/ext/task-graph.schema.json`](../../openspec/ext/task-graph.schema.json)；
实现 = [`scripts/task_graph.py`](../../scripts/task_graph.py)；模板 = `templates/task-graph.json`。

## 1. 必填字段

每张任务必须有：

`task_id`（T01…）/ `title` / `goal` / `scope` / `inputs`（artifact + version/hash）/
`outputs` / `acceptance` / `owner`（专家 slug）/ `depends_on` / `write_set` /
`test_command` / `expected_evidence` / `collaboration` / `status` / `status_log`。

完成态另需：`handoff`（产物、未决项、阻塞项）+ `review`（Spec 轴 + Quality 轴）。
顶层：`authority: workpad`、`collaboration`（mode / rationale / platform_supports_parallel）、
全部完成后 `integration_review`。

状态取值：`pending / ready / running / blocked / review / done`。
状态迁移必须逐条写入 `status_log`，且末态 = `status`；非法迁移（如 pending→running）直接 FAIL。

## 2. DAG 规则

- 依赖必须存在、不得自依赖、不得有环；
- 依赖未全部 `done` 的任务不得标 `ready`；
- `done` 必须有：`outputs` 非空、验收条件非空、证据文件存在且含 `exit=0` / `Tests run…Failures: 0` / `OK`、
  Spec 与 Quality 两轴 `pass`、workpad 台账含该 task_id 的进度记录；
- `blocked` 必须有三段式 brief（缺什么 / 为什么阻塞验收 / 需要人做什么）。

## 3. 三种协作模式

| 模式 | 启用条件 | 机器约束 |
|------|----------|----------|
| `serial` 串行交接（默认） | 强依赖 / 共享文件 / 无法证明写集不重叠 | 同时 `running|review` 的写任务 ≤ 1；任务不得声明并行 |
| `read_only_parallel` 只读调研并行 | 调研、代码阅读、风险分析、测试方案等**不写代码** | 并行任务 `write_set` 必须为空；同时写任务 ≤ 1 |
| `isolated_parallel` 隔离代码并行 | 契约清楚、依赖可切分、写集不重叠 | 每任务声明 `worktree`；未完成且无祖先关系的任务写集**保守判重**；冲突 ⇒ FAIL |

**宿主能力不足时降级**：`platform_supports_parallel=false` 却声明并行 ⇒ FAIL（不得伪造并行）。
隔离并行模式下**不得同时运行串行写任务**（等价于共享写/伪并行）；写集冲突判定是保守的
（前缀包含 / glob 字面匹配），宁可误报也不放过重叠。

## 3.5 实际入口（/sdd 调用）

有 `task-graph.json` 时，Phase 3 **只能**通过入口门禁推进：

```bash
python3 scripts/flow_gate.py dispatch  --change-dir <change> --task T01 --repo <repo>
python3 scripts/flow_gate.py task-done --change-dir <change> --task T01 --repo <repo>
python3 scripts/flow_gate.py merge     --change-dir <change> --repo <repo>
```

- `dispatch`：DAG/依赖/写集/伪并行/owner/worktree 检查；未完成依赖 ⇒ FAIL；
- `task-done`：任务必须 `done`，输出文件存在、测试证据含执行结果、Spec/Quality 双轴 pass、
  workpad 有进度记录；
- `merge`：全部 done + 整体审查 pass + 重跑受影响 `test_command`；测试未执行 ⇒ NOT EVALUATED。

## 4. 隔离工作区流程

```bash
# 1) 创建独立 worktree（拒绝覆盖已存在路径）
scripts/worktree_iso.sh create --task T01 --path ../wt-T01 --base HEAD

# 2) 只在分配的写集内修改；提交前检查越界
scripts/worktree_iso.sh check --path ../wt-T01 --allow "src/a/,tests/a/"

# 3) 任务测试（本票）通过后，由集成者汇总、解决冲突、重跑受影响测试
# 4) 整体评审通过后才清理；默认不删除，需显式 --confirm
scripts/worktree_iso.sh clean --path ../wt-T01 --confirm
```

脚本**不自动删除**用户工作区、**不推送**远端、有未提交改动时拒绝清理。
写集检查按“精确路径或目录前缀”匹配（`src/a` 不会误匹配 `src/ab`）。
合并冲突或测试失败 ⇒ 任务置 `blocked` / 返工，不得标记完成。

## 5. 任务级双重评审

每个代码任务完成后两份轴评审，形状见 `templates/task-review.md`：

1. **Spec 轴**：需求/设计/任务/实现一致；未覆盖要求；scope creep。
2. **Quality 轴**：真实 diff、可读性、边界、测试有效性、安全/维护风险。

机器核对：`reviewer` ≠ `owner`（除非显式 `fix_authorized`）、`diff_sha` 为 40/64 hex 或
`NOT EVALUATED + 理由`、findings 有严重度/位置/状态、`pass` 时不得有 open 的 P0/P1。
**评审者不得替实现者改代码**；修复需单独分配任务并做范围化复审（`fix_authorized` + 复审 diff）。

任务全部完成后必须做一次 `integration_review`：跨任务接口、共享状态、重复实现、契约兼容、
完整测试结果。**单任务也必须有整体审查**（不能因为只有一张票就跳过）。整体审查 `not_evaluated`
时**不得宣称交付完成**。

## 6. 协作状态可追踪

每个任务记录：输入版本、Agent/角色与协作模式、启动/结束/阻塞、修改文件、实际测试命令与结果、
评审结果、未决问题与下一步、交接产物位置。

交接文件形状见 `templates/handoff.md`，核对：
`python3 scripts/task_graph.py handoff --file <handoff.md>`。
handoff 不是总结文件；状态仍写回 workpad。

## 7. 单/多 Agent 对照（评测）

记录文件 = [`eval/collaboration/results.json`](../../eval/collaboration/results.json)；
校验/汇总 = `eval/collaboration/runner/collab_eval.py`。

字段：完成时间、token/成本、返工轮数、有效缺陷/遗漏、误报、无依据扩展、文件冲突数、
测试通过、评审发现数与修复数。**至少 3 组、single+multi 各至少 1 次、输入 hash 可比**；
重复 < 2 ⇒ 只能标 `exploratory`，不得做强结论。

当前状态：`not_evaluated`（本机未执行对照实验）；不得写成"多 Agent 有稳定收益"。

## 8. 校验边界

**机判**：字段齐备、DAG、状态链、写集冲突、证据文件与执行标记、评审形状与阻塞项、交接节形状。
**人判**：任务拆分是否合理、写集是否真的覆盖改动、评审意见质量、并行是否真的互不干扰。


<!-- source: docs/ext/mechanical-constraints.md (phase 3) -->
# 关键执行行为的机械约束盘点

本表回答："哪些要求以前只是 Agent 需要记得做，现在能被脚本检查？"
**机判只核对形状与证据存在性；语义质量仍由人工/专家审查**（每行都写明边界）。

| # | 要求 | 机械约束 | 入口 | 机判边界（不做什么） |
|---|------|----------|------|----------------------|
| 1 | 被派发任务有明确输入/输出/验收/证据 | 任务图必填字段；输入带版本/hash；验收非空 | `task_graph.py validate --stage plan` | 不判断验收条件是否覆盖业务 |
| 2 | 阶段门禁引用本次真实命令与结果 | 门禁行 `baseline-hash` 12 hex + `verified=true`；风险档位完成态复核 | `risk_profile.py check --stage done`；既有 `verify.py workpad` | 不重跑门禁命令 |
| 3 | Agent 声称的测试有运行记录 | 证据文件必须存在且含 `exit=0` / `Tests run…Failures: 0` / `OK`；N/A 不算 | `task_graph.py validate --stage done`；`risk_profile.py` | 不判断测试是否测到正确行为 |
| 4 | handoff 含未决项与阻塞项 | `templates/handoff.md` 七节齐全；测试节含 exit/NE；未决/阻塞须"无"或逐条 | `task_graph.py handoff --file` | 不判断未决项是否完整 |
| 5 | 并行任务写集不冲突 | 三种模式约束；隔离并行写集保守判重；无 worktree/宿主不支持 ⇒ FAIL | `task_graph.py validate` | 保守判定会误报；不证明运行期真的不冲突 |
| 6 | 代码评审检查了实际 diff | `review.spec/quality.diff_sha` 40/64 hex 或 NE+理由；reviewer≠owner；pass 时无 open P0/P1 | `task_graph.py validate --stage done` | 不验证 diff 内容质量 |
| 7 | 门禁 PASS 基于当前版本产物 | 既有 `verify.py workpad` 复算 baseline-hash；drift 五步 | `verify.py workpad` / `reconcile` | 不判断内容是否更好 |
| 8 | 规则按阶段加载且核心不变量在 | 规则包锚点可解析、无重复节、核心不变量齐、每阶段含门禁与执行节、体积下降 | `rules_pack.py verify` | 不判断加载后模型是否真的遵守 |
| 9 | 轻量路线不绕过门禁 | 硬信号拦截、必需产物/门禁/测试证据 | `risk_profile.py check --stage done` | 不判断"低风险"事实是否真实 |
| 10 | NOT EVALUATED 不被当 PASS | CI 映射 0/1/2；允许未评估仍保留状态 | `ci_check.py` | 不判断未评估原因是否合理 |
| 11 | 现有盲测样本不被删改 | B01–B13 与答案键字节基线 | `holdout_eval.py check` | 不判断新增样本质量 |
| 12 | 安装/环境缺失可诊断 | Python/git/文件/revision/挂载/可选依赖 | `doctor.py` | 不自动修复 |

## 入口统一

上述检查由 `scripts/flow_gate.py` 在阶段入口统一调用；**未走 flow_gate 的阶段派发视为无效**。
`/sdd` 与 conductor 已接线，失败状态（FAIL / BLOCKED / NOT EVALUATED）不得放行。

## 仍需人工/专家判断（明确边界）

- 需求是否真正对齐、澄清问题是否该问（意图评测只给评分表，不替代语义判分）；
- 风险信号证据的业务真实性、影响面评估；
- 代码质量、测试有效性、评审意见质量与对抗充分性；
- 多 Agent 拆分是否合理、并行是否真的互不干扰、协作收益是否成立；
- 运行时副本同步授权与安装动作。

## 与核心校验器的关系

本表第 2、7 项复用既有 `verify.py workpad` / `reconcile`，不新增第二套哈希/状态机制。
其余项由扩展脚本承担，**不修改** `verify.py` 的子命令集合，因此不影响
`verify.py commands` 的 42↔42 命令表一致性。
