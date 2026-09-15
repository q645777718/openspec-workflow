# QC Report: symphony-design-adoption（Phase 2 方案质检）

**Change**: `symphony-design-adoption`
**裁判**: Phase 2 `project-manager-senior`（只审不修）
**日期**: 2026-09-14
**审查对象**: `design.md`、5 份 `specs/*/spec.md`、`execution-contract.md`、`tasks.md`
**基线核对对象（非审查对象）**: `proposal.md`、`.openspec.yaml`、`docs/adr/0001`–`0004`、`docs/glossary.md`

---

## 🚦 最终结论（G2 复跑 · 2 行订正后）：`pass`

**返工模式（fatal 门禁必填字段，按 `design.md` §3.4 第 1 条）：`微调回流`**（本轮为同一 `attempt` 的复跑收口）

- 上轮（G2 重过）不通过的 2 行**已复跑通过**：`V3-R3-1`（模板四条齐备 + 显式声明不以 mtime 为判据；实例台账订正后 21 行**无逆序**、无未来戳、订正记录完整披露；承载义务已在契约 §0/notes/AC 三处显式归属 T05 承接轮）、`V4-R2-1`（片段提取规则成为唯一定义、贪婪读法被明文禁用；**我按新规则实跑：四处位置清单外 = 0，四种漂移形态各命中 1 处，嵌套写法切分为 3 个合法片段**）。
- **G2 新基准（我独立复算）：`ffebb932594a`** ✅ 与主 Agent 自述值完全一致；`revision` 仍为 `8224f6692afa`（本轮未改关键文档集 ⇒ 运行时副本无需重同步，两份仍逐字节一致）。
- **无新引入 blocking**；3 项非阻断精度项（🟡T-1 模板一处过期注、🟡T-2 判据措辞范围、🟡T-3 订正取值形式）见复跑小节 §3，**均不要求在本 change 内改规约集**（改了会作废旧哈希并触发又一次 drift，故明确留待下一 change；其中 🟡T-1 落在台账模板、不在被审产物集内，可自由修且不影响哈希）。
- **放行**：G2 由主 Agent 写入台账门禁记录行（`baseline-hash = ffebb932594a`）；此后可继续 Phase 3 收尾与 Phase 4/5。

> **审计轨迹**：rev1 `return-to-phase-1`（6 blocking）、rev2 `pass`、rev2.1 `pass`、G2 重过 `return-to-phase-1`（2 fatal）四段结论原样保留在下方，本结论不覆盖它们。

---

## 🚦 结论（G2 重过 · 规约集回写版，历史记录，保留以备审计）：`return-to-phase-1`

**返工模式（fatal 门禁必填字段，按 `design.md` §3.4 第 1 条）：`微调回流`**（Seam、哈希算法、9 张 ticket、14 条边均无需推翻；缺陷为 2 条 fatal 判据层面的问题）

- **本轮首次逐行实跑**了 5 份规约中标记「验证阶段 = Phase 2 / `project-manager-senior`」的**全部 42 行**（另 3 行标 Phase 1+2 的 advisory 行也一并实跑），清偿了上一轮遗留的**门禁完整性缺口**。逐行总表见文末「## G2 重过（…）§2」。
- **实测结果：40/42 通过；2 行不通过（均为 fatal）** —— `V3-R3-1`（模板缺四条时间戳填写要求 + 实例台账时间戳违例）、`V4-R2-1`（判据二义，不能判为通过）。按规约自身语义，**fatal 不通过 ⇒ G2 不得判 `pass`**。
- 本轮修复的 6 项（🔴#2 四处措辞、§受控修订记录 ×2、顺带 4 项、`V2-R6-1` 扩到 12/12、契约 4 条结构不可满足的 AC）**逐项核实：5 项已修复、1 项部分修复**（顺带第 3 项「R3 时间戳四条」只落到规约层，未落到实现层 ⇒ 直接造成 `V3-R3-1` 不通过）。
- **G2 新基准（我独立复算）：`31e4a6291a60`** ✅ 与主 Agent 自述值**完全一致**；同时复现当前环境戳 `revision = 8224f6692afa`，单文件 `h(f)` 与工作记载逐条一致 ⇒ 算法第三方可复算（详见 §7）。
- 逐项修复清单见文末 §8；**修复落点可全在 Phase 1 + Phase 3 层完成，不需要退回 Phase 0。**

> **审计轨迹**：rev1 `return-to-phase-1`（6 blocking）、rev2 `pass`（附放行前勘误 7 项）、rev2.1 `pass`（勘误复核）三段原样保留在下方，本轮结论不覆盖它们。

---

## 🚦 结论（revision 2，历史记录，保留以备审计）：`pass`（附「放行前勘误 7 项」）

- **6 项 blocking：全部已修复**（逐项实测证据见文末「回归验证（revision 2）」§1）。
- **新增 blocking：无。**
- **non-blocking + N7：全部已处理**（§3）。
- **范围与越界：通过** —— 变更目录外仅 `docs/glossary.md` 一个文件被改动（经授权的单条受控澄清），全部实现文件 mtime 保持 `2026-08-22`（§4）。
- **放行前勘误 7 项（必填，一行级）**：见 §7「放行前勘误清单」。**勘误落实前不得由主 Agent 计算 G2 基准哈希**（否则哈希覆盖的是一份仍含下述文本错位的规约集/契约）。勘误均为文本对齐：不改变任何判据的通过/不通过语义、不改范围、不改 Seam。
- **若主 Agent 认为"放行前勘误"等价于一次退回**，可直接按 `return-to-phase-1` 执行：§7 的清单即修复清单，收到后我只复核这 7 处（预计 5 分钟），不重跑全量质检。

> **披露（裁判自陈）**：勘误第 1 项（`gate-quality` R5 导语的分级表述矛盾）在 revision 1 质检中**被我漏检**，本轮实测发现并如实记录；该项在 rev1/rev2 两版中措辞相同，不属于本轮修复引入的新问题。这一自陈是本报告审计轨迹的一部分。

---

## 🚦 结论（revision 1，历史记录，保留以备审计）：`return-to-phase-1`

**返工模式（fatal 门禁必填字段，按 `design.md` §3.4 第 1 条）：`微调回流`**

- 理由：6 项 blocking 全部是**判据错位、边界归属错位、真值冲突、失败分支缺失**一类缺陷；`design.md` 认定的两个 Seam、`state-machine-semantics` 的哈希算法、5 份规约的矩阵格式**均无需推翻**（Seam 与算法论证通过，见清单 5）。故不适用「推倒重来」。
- attempt 处理：本次退回作用于 **Phase 1 产物修订**，契约 tickets 的 `attempt` 仍为初值 `0`（依 `execution-contract.md`「字段与状态约定」，首次派发才注入 `1`，ticket 级 attempt 不因本次回流递增）。
- 不得「带阻塞项放行」：下列 6 项中任何一项都使**本 change 自身无法通过自己的 G2 门禁**（尤其 B1）或使某张 ticket 的 Acceptance criteria **不可判定**，故不能以 advisory 记录放行。

---

## 一、审查范围与实测基线

| 项 | 实测值 | 出处（实测命令） |
|---|---|---|
| spec 文件数 | 5 | `specs/*/spec.md` |
| Requirement 条数 | **30**（7/6/6/6/5） | `grep -cE '^### R[0-9]+'` |
| spec 内 Acceptance Criteria 条数 | **44**（10/9/9/8/8） | `grep -cE '^- \*\*AC'` |
| Validation Matrix 行数 | **53**（11/10/11/12/9） | `awk` 逐文件计数 |
| 矩阵列数 | **6/6/6/6/6**（全部合规） | 管道符计数 |
| DoD 条目数 | **45**（9/9/10/9/8） | `awk` 逐文件计数 |
| fatal / advisory 行数 | **48 / 5** | V1-11、V2-10、V3-10、V5-3、V5-4 为 advisory，其余 fatal |
| ticket 数 | **9**（T01–T09） | `execution-contract.md` |
| blocking edges | **13** 条，环数 **0**（DAG 成立） | 逐 ticket `Blocked by` 汇总 |
| frontier | **T01**（唯一无阻塞节点，与契约 §0 声明一致） | 同上 |
| `.opencode/skills/` 技能目录 | **24**（+`UPSTREAM.md` 清单文件） | `ls -1 .opencode/skills/` |
| `.opencode/agents/` 专家文件 | **12** | `ls -1 .opencode/agents/` |
| 运行时副本一致性 | 两份 `sdd/SKILL.md` **逐字节一致**（`diff` 为空） | `/Users/amireux/.zcode/skills/sdd/SKILL.md` vs `/Users/amireux/.agents/skills/sdd/SKILL.md` |

---

## 二、8 项质检清单逐条结论

### 1. Spec 完整性 — ✅ 通过（覆盖 100%，见下表）

逐条比对 `proposal.md` 的 16 项条款与 5 份 spec：

| proposal 条款 | 覆盖位置 | 裁定 |
|---|---|---|
| A1 reconcile-before-dispatch | `state-machine-semantics` R1、R2 | 已覆盖 |
| A2 blocked 一等状态 | 同 R5 | 已覆盖 |
| A3 两种返工模式 | 同 R6 | 已覆盖 |
| A4 attempt 进入契约 | 同 R7 | 已覆盖 |
| B1 preflight | `gate-quality` R1 | 已覆盖 |
| B2 门禁分级 + 超时预算 | 同 R2、R3 | 已覆盖 |
| B3 Validation Matrix + DoD 必需章节 | 同 R4 | 已覆盖 |
| B4 审查意见逐条表态 | 同 R6 | 已覆盖 |
| C1 单一持久 workpad（只编辑不新建 / 开工先 reconcile / 环境戳 / Confusions / 临时改动回滚） | `progress-observability` R1、R2、R4 | 已覆盖 |
| C2 进度条目结构化字段 | 同 R3 | 已覆盖 |
| D1 文档单一所有权 | `doc-config-governance` R1 | 已覆盖 |
| D2 修复 config.yaml（幽灵技能 + 路径 + 字段） | 同 R3 | 已覆盖 |
| D3 清理 3 个专家文件残留 | 同 R4 | 已覆盖 |
| E1 SPEC 优先 | `glossary-and-contract-precedence` R3 | 已覆盖 |
| F1 词汇表归属 | 同 R1 | 已覆盖 |
| P4 技能数量口径（提案风险表要求"由 Phase 1 spec 给出唯一定义"） | `doc-config-governance` R2 | 已覆盖 |

**未覆盖项：0。部分覆盖项：0。**

### 2. 一致性 — ❌ 不通过（2 处 blocking + 3 处 non-blocking）

已逐项核对下列字段名的跨文件一致性，**全部一致**：`baseline-hash`（design 10 / specs 4 / contract 4 / tasks 2，无 `baseline_hash` 变体）、`attempt`、`revision`、`drift`、`blocked`、`mode`、`target`、`abs-path`、三段式 brief、门禁分级（fatal/advisory）、`nogit`、`Status` 取值域（design §3.3 与 contract「字段与状态约定」逐字一致）。

**不一致项：**

- 🔴 **B4**：`nogit` 的触发条件三处互斥（见问题清单）。
- 🔴 **B5**：`artifacts.spec.path` 的真值两说（见问题清单）。
- 🟡 **N1**：`gate-quality` R4 第 4 条写「**必须**含『运行时副本已同步…』条目」，而 V4-12 判据写「均已含**或**已由本 capability 的 DoD 覆盖该条」。**实测：5 份规约 DoD 中仅 `doc-config-governance` 含该条（1/5）**，其余 4 份为 0。两处文字冲突。
- 🟡 **N2**：`doc-config-governance` R3 第 4 条要求「每个门禁含分级、被审产物集、phase timeout **与 per-ticket timeout**」，而 `gate-quality` R3 与 V2-4 明确规定 per-ticket timeout **仅 Phase 3 需要**；`execution-contract.md` T04 AC 与 `gate-quality` 一致。`doc-config-governance` R3 为异类。
- 🟡 **N8**：契约 §0 的 ASCII 依赖图中 `T05` 的行进位与 `T07` 的汇合竖线相接，易被读成 `T05 → T07`；文字声明的 T07 阻塞集为 {T03, T04}，不含 T05。

### 3. 可测试性 — ⚠️ 部分不通过（1 处 blocking，实测数字见下）

**实测结果（机械核对，已实跑）：**

| 核对项 | 结果 |
|---|---|
| 每条 Requirement 至少 1 行验证 | 行数比较全部满足（11≥7、10≥6、11≥6、12≥6、9≥5）；但 **2 条 Requirement 无对应验证行**（见 B1） |
| 矩阵列数为 6 | 5/5 通过（实测每行 7 个管道符 = 6 列） |
| 验证方式为可重复步骤（检索/计数/比对/反例演练） | ✅ 无「人工判断是否合理」类措辞（全仓扫描命中数 = 0，仅命中 R4 的禁止条款本身与 V2-6 的判据） |
| `fatal` / `advisory` 分级明确 | 53/53 行均含分级 ∈ {fatal, advisory} |
| DoD 逐条可判 true/false | 45/45 条目为 checklist 句式；三条固定项（全部 fatal 通过 / advisory 已记录结论 / 范围条款）**5/5 齐备** |
| 第三方可照做复算 | ✅ 哈希算法（design §4.2 规范化五条 + 聚合 + 12 位截断）、门禁超时、技能数量口径均可据文复算；V1-3 使用「人工比对…可由第三方在不询问作者的情况下复算出同一字符串」，属 R4 允许的"可重复的人工步骤" |

**不通过项：🔴 B1** —— `state-machine-semantics` 的 **R2**（reconcile 比对语义，含"台账无对应门禁记录行 ⇒ 按 drift 处理"）与 `glossary-and-contract-precedence` 的 **R5**（术语唯一性 / 同义词二选一）**在各自矩阵中没有一行以它们为验证对象**；而 V2-6（fatal）的判据恰是「每条 Requirement ≥ 1 行」。→ 本 change 的 5 份规约示范**通不过本 change 自己的 Phase 2 门禁**（自举失败）。

### 4. Contract 质量 — ❌ 不通过（2 处 blocking）

- **blocking edges 语义正确性**：逐条核对，13 条边在**语义**上均正确（每张 ticket 只依赖真正 gate 它的 ticket）；无环；frontier = T01 与声明一致。✅
- 🔴 **B3**：边集**不满足契约 §0 自己声明的串行化不变式**（「保证同一时刻只有一张 ticket 在编辑同一文件」）。`T04` 与 `T05` 的 `Blocked by` **同时只有 T03**，而两张 ticket 都要编辑 `AGENTS.md` 与 `WORKFLOW.md` 的同一批段落（T04：「`WORKFLOW.md` — 每阶段补 preflight / reconcile 引用 / 门禁分级 + 超时预算 / blocked 出口 四段」+「`AGENTS.md` — 加门禁分级规则…」；T05：「`WORKFLOW.md` — 每阶段进入段加…三步」+「`AGENTS.md` — 写入权分工」）。
- 🔴 **B2**：**专家定义集类改动的归属错位与漏项**（2 处，详见问题清单）。
- **Acceptance criteria 可判过/不过**：48 条 AC 中 46 条为可机械核对的 checklist ✅；**2 类不可判定**（B2 涉及 T03/T05 的 AC 在其阻塞序位置上必为假；B6 涉及 T08 的 AC 在未授权场景下无定义）。
- **tracer-bullet 切片成立性与粒度**：✅ **成立**。§0 把"垂直切片"重定义为「一条规则从权威定义到运行时生效的端到端贯通（权威定义 → 操作步骤 → 可观测字段 → 机械核对项）」，这是 tracer-bullet 在文档治理场景的合理适配；"运行时生效"只在 T08/T09 一次性承诺，并显式引用 `to-tickets` 的 integrate-and-verify 例外条款，未偷减。粒度上 T01/T03/T07/T08 偏宽（单张跨 3–12 个文件），但每张的 acceptance criteria 均可独立核对，属可接受；唯一问题是它与 per-ticket 30 min 预算不匹配（🟡 N5）。

### 5. Seam 正确性 — ✅ 通过

- **Seam A（阶段进入协议）位置成立**：`enter(P, change) → {proceed | drift(gate, action) | blocked(brief)}` 是一个动作、三种返回值的**小接口面积**设计；上游产物集清单、基准哈希、门禁分级、超时预算均不在 interface 上（由实现从规则层读），调用者无需知道"比哪个哈希"。**删除测试成立**：删除该协议后，preflight 三项 + reconcile 比对会散落到 6 个阶段 × 2 类载体（≥12 个浅点），且散落形态**正是 P1/P2 已经失败的形态** → 模块在发挥价值，保留。
- **Seam B（workpad 台账）位置成立**：删除测试论证正确 —— 删除单一台账后 reconcile 必须自行推断"哪个文件说了门禁结论"，退化为自由文本信任（即 P1 的静默失效）；台账把"这个 pass 还有效吗"变成字符串相等比较。写权单一化（门禁记录行仅主 Agent）同时消灭 12 个专家各自造台账格式的分叉风险。
- **被否位置的理由充分**：专家定义（12 个浅点 + 看不到跨阶段 drift + 一改规则改 12 处）、配置清单（静态声明不能承载"当时审了什么"这类运行时事实）、每阶段内部步骤（同 Seam A 删除测试）、独立状态机组件（跨越"文档治理"范围 + 本仓库无可执行宿主）—— 4 条理由均充分，无遗漏的备选位置。
- 💭 唯一保留意见：Seam A 的"两个真实 adapter"论证偏弱 —— 「文档 adapter」与「运行时 adapter」是**同一执行者（主 Agent）**的两种载体，严格说不构成两个独立 adapter。但 seam 成立的结论不依赖该论证（删除测试独立成立），故不影响裁定。

### 6. 范围合理性 — ✅ 通过（无 scope creep、无偷减；3 项待记录）

**逐项裁定：**

| Phase 1 引入的机制 | 裁定 | 依据 |
|---|---|---|
| G0–G5 / GA–GC 的具体超时数值（45/30/180/60/20 min） | **属实现细化** | proposal B2 只要求"配超时预算（phase timeout 与 per-ticket timeout）"，未规定数值；且**实测：无任何 spec / contract 的判据硬编码这些数值**（V2-4、T04 AC 均只判"存在"。故不构成不可改的硬编码）。但见 🟡 N5 |
| T07 声称的「12 边界补齐」 | **属提案范围** | `proposal.md:195` 原文：「**专家 Agent（12 个文件的边界段需与门禁/状态语义对齐**；其中 3 个另需清理人设残留）」—— 提案明确要求 12 个文件的边界段对齐 |
| T04 给 Phase 2 新增三项机械核对项（矩阵格式 / DoD 格式 / 规约无路径） | **属提案范围 + 既有边界的机械化** | 前两项 = proposal B3 明文要求"把 Phase 2 的可测试性从主观判断变成**机械核对**"；第三项 = `AGENTS.md` Phase 1 专家边界既有条款「spec 不含具体文件路径或代码片段」的机械化。归类"既有边界的机械化"**成立** |
| 门禁编号体系（G0–GC） | **属实现细化** | 台账 `gate-id` 列（spec `state-machine-semantics` R3 / `progress-observability` R3）必须有可写值；编号只出现在 `design.md` 与契约（允许载体），未进入 spec |
| `AGENTS.md` 的技能库「本地偏差登记」段落（`doc-config-governance` R5） | 🟡 **属范围外的最小新增**（记录项 N7） | proposal 的 A–F 条款与 D2/D3 均未提出该机制；提案只声明"技能库正文不改"。它属同 capability 的落地手段且不改变阶段划分/四条铁律，但 V4-10 将其列为 **fatal** 判据 → 需用户确认一次 |
| `state-machine-semantics` R2 的"台账无记录行 ⇒ 按 drift 处理" | 💭 属实现细化（A1 的自然推论） | A1 只说"不等即 drift"，未说"无可比基准"；此处推论方向正确（更严格），建议保留 |
| `glossary-and-contract-precedence` R3 的"回写规约 ⇒ 触发上游门禁作废" | 💭 属实现细化（A1 × E1 的联动） | E1 只要求"同 change 回写"；联动条款是 A1 的直接应用，方向正确 |

**偷减检查：** proposal「受影响文件」清单 8 类（`AGENTS.md` / `WORKFLOW.md` / `README.md` / `config.yaml` / 12 个专家 / 3 份台账模板）**全部有 ticket 承载**；`.opencode/skills/**` 与 `CONTEXT.md` 的"明确不修改"在 5 份 spec + 契约 + `tasks.md` §8 均有对应冻结条款。**未发现偷减。**唯一覆盖缺口是"专家定义集的写入权句"（B2-ii，属归属漏项而非范围偷减）。

### 7. 设计决策不违反 ADR — ⚠️ 部分通过（1 处 blocking）

逐篇核对 ADR-0001 ~ 0004：

| ADR | 核对结果 |
|---|---|
| ADR-0001（唯一权威状态 + reconcile，内容哈希不得依赖 git） | ⚠️ **1 处冲突（B4）**：spec 侧（`progress-observability` R2、design §4.2）与 ADR 一致；但 `docs/glossary.md` 的 `workpad 环境戳` 条目把回退条件写成 git 可用性，与两者互斥。另有 💭 S1（design §4.2 对"即使目标项目是 git 仓库也不取 SHA"的扩展强于 ADR 文本） |
| ADR-0002（blocked 一等状态 + 三段式 brief + 不计入 phase timeout） | ✅ 无偏离。`state-machine-semantics` R5 与 ADR-0002 逐条对应；ADR-0002 后果段要求的"在超时预算里明确 blocked 不计入"由 V1-8 / V2-5 双门禁覆盖 |
| ADR-0003（三份文档单一所有权） | ✅ 无偏离。`doc-config-governance` R1 的表格与 ADR-0003 的表格逐字对应；ADR-0003 指出的"门禁分级 vs 超时值"边界模糊，由 R1 尾部与 V4-1 显式覆盖 |
| ADR-0004（词汇表独立于 `CONTEXT.md`） | ✅ 无偏离（且为增强）。ADR-0004 的缓解措施写"列为 Phase 1 的 advisory 检查项"，`glossary-and-contract-precedence` R2 扩展为"Phase 1 自查 + Phase 2 复核"（advisory 分级不变），属**加强**而非偏离 |

### 8. Phase 1 移交的 5 项待裁定 — 逐项结论

| # | 待裁定项 | 结论 |
|---|---|---|
| 1 | glossary 措辞 vs ADR-0001 | 🔴 **裁决成立；必须在同一 change 内修正 glossary 措辞，不可留待后续 change**（理由见「待裁定结论」§1） |
| 2 | T08 的仓库外写权限 | **保留该 ticket**；**必须附加**"未授权 ⇒ 降级 advisory + 报告中显式声明本变更运行时不生效"的条件（🔴 B6） |
| 3 | T04 的三项 Phase 2 机械核对项归类 | ✅ "既有边界的机械化"**成立**（1、2 项是 B3 的机械化，第 3 项是既有架构师边界的机械化） |
| 4 | 门禁超时默认值是否属范围外 | **属实现细化，不属范围外**；可保留在配置清单/执行文档，但需标注"默认值，可调"并解决 N5（per-ticket 预算与粒度不匹配） |
| 5 | glossary 检查归属（Phase 1 自查 + Phase 2 复核，advisory） | ✅ **合理**；与 ADR-0004 的缓解意图一致（属增强），与 `glossary-and-contract-precedence` R2 一致 |

---

## 三、问题清单

### 🔴 Blocking（必须退回 Phase 1 修复，6 项）

**B1 — 本 change 的 5 份规约通不过自己的 Phase 2 门禁（自举失败）**
- 位置：`specs/state-machine-semantics/spec.md` R2（第 23–29 行）与 V1-1…V1-11（第 116–126 行）；`specs/glossary-and-contract-precedence/spec.md` R5（第 54–58 行）与 V5-1…V5-9（第 91–99 行）；判据出处 `specs/gate-quality/spec.md` R4 第 1 条 / V2-6（第 134 行）。
- 判据：`gate-quality` R4 要求"每条 Requirement **至少一行**"验证，V2-6（fatal）以该条为判据。实测：`state-machine-semantics` 的 **R2**（比对动作 + "台账无对应门禁记录行 ⇒ 按 drift 处理"）无任何一行的验证对象是它（V1-6 验证的是 R4 的后果路由）；`glossary-and-contract-precedence` 的 **R5**（一个概念一个术语 / 近义词二选一）无对应行（V5-3 判据针对"词汇表未重复收录方法论词"，属 R1 第三分项）。
- 影响：Phase 2 对"规约集"执行 V2-6 时，本 change 自身即 fatal 不通过；且该判据**无法被第三方机械核对**（矩阵行不含 Requirement 引用，只能按行数粗比 11≥7），这正是两条 Requirement 漏行未被发现的原因。
- 修复要求：① 为 R2、R5 各补 ≥1 行（R2 建议验证"无记录行按 drift 处理"这一独立条款；R5 建议验证"同义词二选一 / `_Avoid_` 词的禁止性"）；② 在验证项 ID 或列定义中建立 **R ↔ V 的显式对应**（如 `V1-R2-1`），使"每条 Requirement ≥ 1 行"可机械核对；③ 若因此改动矩阵列数，须同步改 `gate-quality` R4 的列定义。

**B2 — 专家定义集类改动的归属错位与漏项（2 处）**
- **(i) AC 归属与阻塞序倒置**：`execution-contract.md` T03 的 AC 第 5 条要求「blocked 三段式 brief 形状进入简报模板与 **12 个专家边界段**」；但 12 个专家文件的编辑落在 **T07**，而 `T07 Blocked by: T03, T04`。→ T03 完成时其 AC 必为假；T03 的 AC 在其自身阻塞序位置上**不可判定**。T05 的 spec 侧 AC（`progress-observability` AC8：写入权分工"在规则层与**专家定义集中**一致"）同理。
- **(ii) 漏项**：`specs/progress-observability/spec.md` Implementation Notes 明确要求「写入权分工须同时体现在**规则文档**（谁写什么）与**专家定义集的边界段**（专家只能写自己区段）」，V3-9（fatal）的判据也要求核到"专家仅可写自身 ticket 区段"。但**没有任何 ticket 承载专家定义集的这一编辑**：T05 的 implementation notes 只写 `AGENTS.md`；T07 的"三类句子"是门禁分级 / blocked 三段式 / 返工模式义务，**不含写入权**。→ V3-9 在实现后必然 fatal 不通过。
- 修复要求：把"专家定义集边界段的 blocked 三段式 / 写入权分工"明确归属到 **T07**（并同步 T03/T05 的 AC 措辞为"已由 T07 承载"或在 T07 引入后再判），同时补上 T07 的第四类句子"写入权范围（仅自身 ticket 区段）"；若选择让 T03/T05 自己编辑专家文件，则必须把它们加入 T03/T05 的 implementation notes 并处理与 T07 的文件冲突。

**B3 — T04 与 T05 并发编辑同一批文档，违背契约 §0 的不变式**
- 位置：`execution-contract.md` §0「文件编辑冲突的串行化」（第 29 行）与 T04/T05 的 `Blocked by`（第 129、157 行）。
- 判据：§0 声明「blocking edges 被刻意设计成近似线性链 —— 保证同一时刻只有一张 ticket 在编辑同一文件」。实测：`T04 Blocked by: T03`、`T05 Blocked by: T03`，两张 ticket 都可立即开始，且各自都要编辑 `AGENTS.md` 与 `WORKFLOW.md` 的同一批段落（T04：`WORKFLOW.md` 每阶段的 preflight / reconcile 引用 / 门禁分级 + 超时预算 / blocked 出口四段；T05：`WORKFLOW.md` 每阶段进入段的 reconcile 三步 + `AGENTS.md` 写入权分工）。
- 影响：并行派发（运行时协议鼓励并行）会造成同一文件的双写丢失；这与本 change"消灭静默失效"的立论直接冲突。
- 修复要求：`T05 Blocked by` 改为 `T03, T04`（并同步 §0 的依赖图与 `tasks.md` 第 8 行的执行顺序表述），或把 T05 对 `WORKFLOW.md`/`AGENTS.md` 的编辑并入 T04 的 implementation notes。

**B4 — `nogit` 触发条件三处互斥，且修正落点被本 change 自己封死**
- 位置：`docs/glossary.md` 第 24 行（`workpad 环境戳`：「`<revision>` **优先取关键文档内容哈希的短前缀；本仓库无 git 历史时取字面量 `nogit`**」）vs `design.md` §4.2（第 316–317 行：「关键文档集任一文件**缺失或不可读** → `revision = nogit`」）vs `specs/progress-observability/spec.md` R2（第 36 行，同 design §4.2）；封死落点见 `tasks.md` §8（第 123 行「不改写 Phase 0 产物的语义（提案 / 变更清单 / 决策记录集 / **词汇表正文**）」）与 `proposal.md:212-214`（「本次已交付（Phase 0 产物，**不再修改**）… 词汇表」）。
- 判据：本仓库**无 git 历史**（`.git` 不存在）。按 glossary 的措辞，本仓库 `revision` 恒为 `nogit`；按 design/spec，`revision` 恒为内容哈希前 12 位。两者在同一环境给出相反取值。且 `doc-config-governance` R6 明确派生标记的目的是「使『副本是否落后于规则集』成为**一次字符串比较**」——若恒为 `nogit`，该比较恒真，R6 与 T08 的核心交付（防再漂移）在实现层**直接失效**。
- 加重因素：`glossary-and-contract-precedence` R3 的裁决优先级规定「**词汇表 / 决策记录集 > 单份规约的用词**」，且 R1/R5 规定词汇表是机制术语的**唯一定义点**。→ 不改措辞时，词汇表将**反向覆盖** spec。
- 修复要求（二选一，必须在本 change 内定案）：① 在**同一 change 内**受控修订 `docs/glossary.md` 该行（改为"关键文档集任一缺失或不可读 → `nogit`；**不依赖 git**"），并在 `doc-config-governance` R5 或 `glossary-and-contract-precedence` R1 中写明"本次对既有条目的修订属**语义澄清**，不新增机制词"；② 或者，若裁定 glossary 措辞为权威，则 `progress-observability` R2 与 `design.md` §4.2 必须改写为"本仓库无 git 历史 ⇒ `revision` 取 `nogit`"，并同步解释 R6 的字符串比较如何仍具意义。**并必须消解 `tasks.md` §8 与 `proposal.md:212` 的"不再修改词汇表正文"与 `glossary-and-contract-precedence` R2「语义有变的术语**必须在同一个 change 内**回写词汇表」之间的自相矛盾。**

**B5 — 产物路径真值冲突 + 判据不可满足（`artifacts.spec` 二义；`qc-report`/`review-report` 无对照物）**
- 位置：`proposal.md:34`（「`artifacts.spec.path: specs/` —— 实际是 **`openspec/specs/`**（见 `docs/agents/domain.md`）」）vs `specs/doc-config-governance/spec.md` R3 第 3 条（「…声明值必须与**执行文档**所述的真实落地位置一致（核对方式：逐条比对执行文档的产物段）」）vs `WORKFLOW.md:119`（「`openspec/changes/{name}/specs/` — 规约」）vs `execution-contract.md` T06 AC 第 3 条（「配置清单的每条产物路径与 `WORKFLOW.md` 产物段逐条一致（不一致项 = 0）」）。
- 判据：`openspec/specs/` 与 `openspec/changes/{name}/specs/` 是两个不同目录，`artifacts.spec.path` 只能取其一。按 proposal P3（提案 = 范围权威）取 `openspec/specs/`，则 T06 的"与执行文档产物段逐条一致"**必然失败**；按执行文档取 `openspec/changes/{name}/specs/`，则违反提案 P3 的真值断言。**两者的 AC 不可能同时满足。**
- 二次缺口：`WORKFLOW.md` 的产物段（第 80–83、118–120、152–153、196–199、255–258、287–289 行）**只给出规约与契约的路径**；Phase 2 的质检报告（第 153 行）与 Phase 4 的审查报告（第 256 行）**只有名称、没有路径**。→ `artifacts.qc-report.path` / `artifacts.review-report.path` 按 doc-config R3.3 与 T06 AC 的"逐条比对执行文档产物段"**无对照物，不可判定**。（另：`artifacts.contract.path: execution-contract` 无 `.md` 扩展名，而实际文件为 `execution-contract.md`。）
- 修复要求：① 裁定 `artifacts.spec` 的指代（change 局部规约 or 共享规约）并写入 spec 的**可核对判据**（同时修正 proposal P3 的断言口径或指出其指代）；② 在执行文档补齐质检报告 / 审查报告的产物路径，或把 R3.3 与 T06 AC 的核对方式改为"与契约的 implementation notes 逐条比对"。

**B6 — T08 在"用户不授权仓库外写"场景下无失败分支，AC 不可判定**
- 位置：`execution-contract.md` T08（第 229–257 行，尤其 AC 第 1、2、4、6 条与 implementation notes 末行「**仓库外改动**：仅限这两个文件，且必须由用户显式授权后进行」）；`design.md` §5.1 第 4 步（第 345 行「在它同步之前，本变更的规则在运行时不生效（变更成为死文档）」）与 §5.3（第 360 行）。
- 判据：T08 的两份副本位于 `/Users/amireux/.zcode/skills/sdd/SKILL.md` 与 `/Users/amireux/.agents/skills/sdd/SKILL.md`（**实测：两份当前逐字节一致**，这是本变更唯一的仓库外改动）。若用户不授权，T08 的 AC「两份副本逐字节比对差异为空」「每份含派生标记…」既无法判"过"（不能改），也不应判"不过"（未授权不是缺陷）；而 T09 阻塞于 T08、G3/G4/G5 又阻塞于 T09 → 整条关键路径无既定出口。契约未写降级路径。
- 修复要求：**保留 T08**（删除它会让 A1/B1/B4 等规则停留在文档层，与设计 §5.1"运行时副本是本变更的编译产物"矛盾），并**附加条件**：未获用户授权时 T08 降级为 `advisory`（依 `gate-quality` R2 的 advisory 语义"只记录不阻断"），但必须 (a) 在 Phase 3 报告中**显式声明"运行时副本未同步 ⇒ 本变更在运行时不生效（死文档状态）"**，(b) 在台账门禁记录行/进度条目中记录该结论与用户未授权的事实，(c) 在 T09 与 5 份规约的 DoD 中把"运行时副本已同步且派生标记 revision 已更新"条目标注为"未授权时按 B6 降级条件处理"，(d) 把该事实作为遗留风险移交 Phase 5 与下一 change。

### 🟡 Non-blocking（可放行但需记录，5 项）

- **N1**：`gate-quality` R4 第 4 条（"必须含"）与 V4-12（"或已由本 capability 的 DoD 覆盖"）措辞冲突；**实测仅 1/5 份 DoD 含"运行时副本已同步"条**（`doc-config-governance` 有，其余 4 份为 0）。修复：把 R4 第 4 条改为"**本 change 的规约集中至少一份** DoD 必须含该项，其余 capability 引用之"（与 V4-12 对齐），或让 5 份都含。
- **N2**：`doc-config-governance` R3 第 4 条要求"每个门禁含…phase timeout 与 **per-ticket timeout**"，与 `gate-quality` R3 / V2-4 / T04 AC（"仅 Phase 3 另有 per-ticket timeout"）冲突。修复：改 R3 第 4 条措辞。
- **N3**：V4-3 与 T08 AC 第 5 条的判据过字面（"裸的『19 个技能』"）。**实测漂移文本不是字面形式**：`/Users/amireux/.zcode/skills/sdd/SKILL.md:28` 写「`<home>/.opencode/skills/<name>/` | **19 个方法论技能**（中文版…）」，而该目录实有 24 个技能目录。按现文字，该处**漏检**（契约 T08 的 implementation notes 已点名这段文本，故实现可能修对，但判据本身不成立）。修复：判据改为"任何与实有 24 个技能目录数不一致的计数表述命中数 = 0"。
- **N5**：G3 的 **per-ticket 30 min** 与 T03（6 个文件、7 条 AC）、T07（12 个文件、5 条 AC）、T08（8 类规则 + 派生标记 + 头部差异清单）的实际工作量不匹配；一开工就可能触发"报告并停下"，把正常工作量误判为挂起。修复：允许 per-ticket 预算随 ticket 声明，或为 T03/T07/T08 单列预算。
- **N7**：`AGENTS.md` 的技能库「本地偏差登记」段落（`doc-config-governance` R5、T01、V4-10 **fatal**）是 proposal A–F 未列的机制（提案仅声明"技能库正文不改"）。修复：在 spec 的 Implementation Notes 或其来源处注明这是 Phase 1 新增的落地手段，取得用户确认；若用户不采纳，须同步删除 V4-10、T01 AC 与 R5 第 3 条。
- **N8**：契约 §0 依赖图中 T05 的行进位与 T07 的汇合竖线相接（易读成 `T05 → T07`），与文字声明不符。修复：重画或加注。
- **N9**：T01 的 AC 未覆盖 proposal 对 `AGENTS.md`（"移除与 `WORKFLOW.md` 重复的阶段执行细节"，`proposal.md:182`）与 `WORKFLOW.md`（"删除属于决策的重复内容"，`proposal.md:184`）的去重动作；可判定的去重判据只落在 `README.md`（T01 AC 第 3 条、V4-1 同）。修复：V4-2 的事实清单扩展为"阶段数 / 阶段名 / 阶段执行细节 / 专家数 / 技能数 / 门禁分级 / 超时值"，或为两份文档各补一条去重 AC。
- **N10**：`design.md` §3.2 的门禁表把 **G1** 列为 `fatal` 且"被审产物集 = —（不另设）"，与 `gate-quality` R2（"门禁表必须同时给出被审产物集"）和 `state-machine-semantics` R3（"被审产物集为空 ⇒ 该门禁不得通过，由 preflight 拦截"）冲突 —— 若 Phase 3 照表把 G1 写进 `gates:` 段，将产生一个"必然不得通过"的 fatal 门禁。修复：把 G1 移出门禁清单（标为"非门禁，仅 Phase 1 阶段预算标签"）或给它一个具体被审产物集。

### 💭 建议（4 项）

- **S1**：`design.md` §4.2 的"**即使目标项目是 git 仓库也不取 SHA**"强于 ADR-0001 的文本（ADR-0001 的理由是"本仓库不是 git 仓库"）。`target` 字段可能指向一个**是 git 仓库的目标项目**，建议在 ADR-0001 或 spec 补一句理由，避免后续被质疑"为何不用 SHA"。
- **S2**：门禁超时数值只出现在 `design.md` §3.2，而权威落点是执行文档（`gate-quality` R3：超时预算属"操作"）。建议 Phase 3 在 `design.md` 或归档说明标注"§3.2 的数值为设计期默认值，权威落点见执行文档"，避免成为第二定义点。
- **S3**：`docs/glossary.md` 的 `preflight` 条目直接写了两个目录路径（`.opencode/skills/`、`.opencode/agents/`）与文件名 `config.yaml`，与 `design.md` §1.4 的通则"路径只在契约里，规格只说角色"风格不一致（词汇表不在 V2-8 的扫描范围内，故不构成违规）。建议在 B4 的受控修订中一并决定是否改为资产角色名。
- **S4**：T08 的 AC 未要求清除运行时副本正文中与"权威源 = 规则集"相冲突的表述：`SKILL.md:16`「## 1. 工作流主目录（规则集，**只读**）」+ `:19`「**不要修改规则集目录**」、`:80`「规则集中如引用不存在的技能/专家，以 … `UPSTREAM.md` **与本文件清单为准**」。建议补一条 AC（"副本正文无与『权威源为规则集、副本不得独立演进』相冲突的表述"）。
- **S5**：`design.md` §4.2 标题写「baseline hash」（带空格），字段名一律为 `baseline-hash`（下划线连字符）。极小的一致性问题。

---

## 四、8 项清单裁定表

| # | 清单项 | 裁定 | 主要证据 |
|---|---|---|---|
| 1 | Spec 完整性 | ✅ 通过（16/16 条款全覆盖，0 遗漏） | 逐条比对表（本报告 §二.1） |
| 2 | 一致性 | ❌ 不通过 | 🔴 B4（`nogit` 触发条件）、🔴 B5（`artifacts.spec.path`）；🟡 N1/N2/N8 |
| 3 | 可测试性 | ⚠️ 部分不通过 | 列数 6/6、DoD 三固定项 5/5、"人工判断"类 0；🔴 B1（R2、R5 无验证行 → 自举失败） |
| 4 | Contract 质量 | ❌ 不通过 | 边语义正确、无环、frontier=T01 ✅；🔴 B3（T04∥T05）、🔴 B2（AC 归属/漏项）；粒度可接受但见 🟡 N5 |
| 5 | Seam 正确性 | ✅ 通过 | Seam A/B 删除测试成立；4 个被否位置理由充分；💭 仅"两个 adapter"论证偏弱 |
| 6 | 范围合理性 | ✅ 通过 | 无 scope creep、无偷减；3 项裁定见 §二.6；🟡 N7（偏差登记段落待确认） |
| 7 | 不违反 ADR | ⚠️ 部分通过 | ADR-0002/0003/0004 ✅；ADR-0001 ⚠️（🔴 B4）；💭 S1 |
| 8 | 5 项待裁定 | 见 §二.8（1 项 blocking、1 项需附加条件、3 项成立） | — |

---

## 五、5 项待裁定的明确结论

1. **glossary 措辞 vs ADR-0001** —— Phase 1 的裁决（**哈希优先 + 关键文档集不可读时回退 `nogit` + 完全不依赖 git**）**成立**：它是唯一自洽解（ADR-0001 只禁止"用提交号"，不规定 revision 的触发条件；若按 glossary 字面在无 git 环境恒取 `nogit`，则 `doc-config-governance` R6 的"一次字符串比较"恒真，防再漂移机制失效）。**但必须在同一 change 内修正 `docs/glossary.md` 第 24 行的措辞，不得留待后续 change**：词汇表是机制术语的唯一定义点且优先级高于单份规约（`glossary-and-contract-precedence` R1/R3/R5），不改即反向覆盖 spec；且该 change 自身的 R2"双向纪律（语义有变须同 change 回写词汇表）"正是为这种情况写就。**修复的前提是先消解 `tasks.md` §8 与 `proposal.md:212` 的"词汇表正文不改"与该纪律之间的矛盾（这是 Phase 1 必须做出的显式裁定，也是本项被判 blocking 的原因）。**
2. **T08 的仓库外写权限** —— **应保留**（它是本变更唯一让规则"运行时有牙齿"的 ticket；删除它会使 A1/B1/B4 等规则永远停留在文档层，违背 design §5.1"运行时副本是规则的编译产物"）。**必须附加降级条件**：未获用户授权时降级为 `advisory`（依 `gate-quality` R2 的 advisory 语义），并在 Phase 3 报告、台账门禁记录行与 5 份规约 DoD 中**显式声明"运行时副本未同步 ⇒ 本变更在运行时不生效（死文档状态）"**，同时作为遗留风险移交 Phase 5 与下一 change。**不加该条件时 T08 的 AC（"两份副本逐字节差异为空"等）在可预见场景下不可判定** → 判为 🔴 B6。
3. **T04 的三项 Phase 2 机械核对项** —— 归类为"既有边界的机械化"**成立**：三项中前两项（Validation Matrix 格式 / DoD 格式）是 proposal **B3** 明文要求（"把 Phase 2 的可测试性从主观判断变成**机械核对**"）的直接落地；第三项（规约集内不得出现文件路径与代码片段）是 `AGENTS.md` Phase 1 专家边界既有条款的机械化，且解释该规则为何对本类"文档治理 change"依然成立（治理对象是文件，规则描述的是角色之间的所有权与引用关系）。**不属范围外。**
4. **门禁超时默认值（G0 45m / G1 60m / G2 30m / G3 per-ticket 30m + phase 180m / G4 60m / G5 20m）** —— **属实现细化，不属范围外**（proposal B2 要求"配超时预算"，D2 要求 `config.yaml`"补齐门禁分级与超时预算字段"；且**实测无任何 spec/contract 判据硬编码这些数值**，因此保留它们不会造成"不可改"的硬编码）。裁定：**保留在配置清单/执行文档**（权威落点为执行文档），但需 ① 标注为"设计期默认值、可由用户/主 Agent 调整（调整须同 change 回写）"；② 解决 🟡 N5（per-ticket 30 min 与 T03/T07/T08 的粒度不匹配，否则正常工作量会被误判为挂起）。
5. **`docs/glossary.md` 的检查归属（Phase 1 自查 + Phase 2 复核，advisory）** —— **合理**：它与 ADR-0004 的缓解措施同向（ADR 写"列为 Phase 1 的 advisory 检查项"，本 change 增强为"Phase 1 自查 + Phase 2 复核"，分级仍为 advisory），与 `glossary-and-contract-precedence` R2 完全一致（"不阻断 pass，但必须记录结论"），并落在 `gate-quality` R4 的"由谁在哪个阶段验证"列中。**不构成 ADR 偏离，也不构成范围蔓延。**

---

## 六、放行条件（退回 Phase 1 的修复清单）

**前置：以下 6 项全部修复并复审通过，才允许进入 Phase 3（G2 通过 + 由主 Agent 对"规约集 + 契约 + 设计说明"写入基准哈希）。**

| 序 | 修复项 | 验收判据（可机械核对） |
|---|---|---|
| 1 | B1：为 `state-machine-semantics` R2、`glossary-and-contract-precedence` R5 各补 ≥1 行验证行；建立 R↔V 显式对应 | 每份规约"每条 Requirement ≥ 1 行"可由第三方逐条核对（不再依赖行数粗比） |
| 2 | B2：把"专家定义集边界段的 blocked 三段式 / 写入权分工"归属 T07（补第四类句子），修正 T03/T05 的 AC 措辞与阻塞关系 | T03/T05 的 AC 在其完成时全部可判为真；V3-9 有明确承载 ticket |
| 3 | B3：`T05 Blocked by: T03, T04`（同步 §0 依赖图与 `tasks.md` 执行顺序） | 同一时刻只有一张 ticket 编辑同一文件（逐 ticket 文件清单无交集且无并发） |
| 4 | B4：本 change 内受控修订 `docs/glossary.md` 第 24 行措辞（或裁定反之并改写 spec/design）；消解 `tasks.md` §8 / `proposal.md:212` 与 R2 双向纪律的矛盾 | `revision` 的取值规则在词汇表、design §4.2、`progress-observability` R2 三处**字面一致**；且无"本仓库无 git 历史即取 nogit"的表述 |
| 5 | B5：裁定 `artifacts.spec` 的指代并修正 proposal P3 或执行文档；在执行文档补齐质检报告/审查报告的产物路径（或改核对方式）；处理 `execution-contract` 的扩展名 | T06 AC 的"不一致项 = 0"对每一条产物路径均可判定 |
| 6 | B6：为 T08 补"未授权 ⇒ 降级 advisory + 显式声明变更未生效"的条件与 AC/DoD 条目 | 未授权场景下 T08 的 AC 有明确的过/不过判据（不依赖"是否授权"作为隐含前提） |

**建议随修复一并处理（不阻断放行）**：🟡 N1、N2、N3、N5、N7、N9、N10 与 💭 S1–S5；其中 **N7（偏差登记段落）需用户确认一次**，**N5 与门禁超时默认值（待裁定 4）一并裁定**。

---

## 七、裁判声明

- 本报告只出结论与证据，**未修改任何 spec / contract / design / tasks / 实现文件**（新增文件仅本报告 `qc-report.md`）。
- 报告中列为 🔴 blocking 的 6 项，每一项都给出可核对的文件与行号 + 判据；未列出的清单项（完整性、Seam、范围）均按原样通过，不做放水、不造伪问题。
- 本报告的返工模式字段（`微调回流`）依 `design.md` §3.4 为**必填**；主 Agent 有确认或改判权（改判须写入台账 `mode` 字段并给出理由），用户可推翻。

---

# 回归验证（revision 2）

**范围声明**：本轮只做回归验证（核对 6 项 blocking 的修复、8 项 non-blocking + N7 的处理、是否引入新 blocking、范围与越界、两项待确认裁定、第 7 项风险），**未重跑全量质检**。全部结论基于实跑命令的实测输出，不采信 Phase 1 的自述数字（自述数字已逐项复算，结果见下）。

## §0 实测基线（复算 Phase 1 自述）

| 项 | Phase 1 自述 | 实测 | 裁定 |
|---|---|---|---|
| 5 份规约矩阵行数 | 13/11/11/11/10（总 56） | **13/11/11/11/10（总 56）** | ✅ 自述准确 |
| R↔V 差集 | 5/5 为空 | **5/5 为空** | ✅ 一致 |
| ID 异常/重复 | 未声明 | **异常 0、重复 0、反向差集（V 引用不存在的 R）0** | ✅ |
| 矩阵列数 | 六列 | **6/6/6/6/6** | ✅ |
| fatal / advisory | 未声明合计 | **51 / 5**（advisory = V1-X-1、V2-X-1、V3-R5-1、V5-R1-3、V5-R2-1） | ✅ |
| DoD 条目 | 未声明 | **50**（三条固定项 5/5） | ✅ |
| ticket 数 / attempt 覆盖 | 9 | **9 / 9** | ✅ |
| blocking edges | 14 条 | **14 条**（T02 1 / T03 2 / T04 1 / T05 2 / T06 1 / T07 2 / T08 4 / T09 1） | ✅ |
| G1 门禁条目残留 | 已移除 | **0 处残留**（design/specs/contract/tasks 全扫） | ✅ |
| 旧式 ID（`V<n>-<m>`）残留 | 未声明 | 仅 `design.md:462/467`（记录"V4-10 已删除"的历史说明，属正确用法） | ✅ |

## §1 6 项 blocking 逐项核实

### B1 —— ✅ **已修复**（独立实跑，不采信自述）

- **R↔V 差集：我按 Phase 1 定义的判据亲自跑了一遍** —— 对每份规约提取 `### R<n>` 集合，与矩阵 ID 中段（`<能力前缀>-R<需求号>-<序号>` 的 R 号）求差集：`doc-config-governance`(1–6)、`gate-quality`(1–6)、`glossary-and-contract-precedence`(1–5)、`progress-observability`(1–6)、`state-machine-semantics`(1–7) **5/5 差集为空**；反向差集（V 引用了不存在的 R）**5/5 为空**。
- **补齐的行确实存在**：`V1-R2-1`（reconcile 三分支，对应 R2 此前无验证行）、`V1-R6-2`（attempt 计数语义 + prompt 注入）、`V5-R5-1`（术语唯一性）、`V2-R4-3`（R↔V 覆盖差集本身）。
- **Requirement 侧同步补齐**：`state-machine-semantics` R2 已把比对结果展开为三分支（相等/不等/无记录行 ⇒ 按 drift），R6 补入计数与注入语义；`glossary-and-contract-precedence` R5 补入"第二定义点 + `_Avoid_` 词禁止性"的可核对口径。
- **ID 方案自洽**：`<能力前缀>-R<需求号>-<序号>`；跨能力核对行 `-X-` 共 2 行（`V1-X-1`、`V2-X-1`），**均为 advisory**，与 R4 第 1 条"`-X-` 必须 advisory、不参与 R↔V 计数"一致；ID 全 change 内唯一、无格式异常；列数仍为 6（未靠加列破坏 R4 的列定义）。
- **判据落地**：`gate-quality` R4 第 2 条 + R5 第 1 项 + `V2-R4-3`（fatal）+ T04 AC 均含"从 ID 中段解析需求号 → 求差集 → 必须为空"，**且明确写了"不得只靠行数粗比"**（这正是 rev1 漏检两条 Requirement 的根因）。
- 残留：`gate-quality` R5 导语的分级措辞矛盾（见 §7 勘误第 1 项），**不属 B1**。

### B2 —— ✅ **已修复**

- 专家定义集编辑**统一归 T07**：T07 的 What it delivers 明文"本变更中所有编辑专家定义集的改动全部集中在本 ticket"；T03 / T05 各加 implementation notes 的「**不做**：不编辑 `.opencode/agents/*.md`」+ AC 断言（T03 AC 末条"本 ticket 未编辑 `.opencode/agents/*.md`（改动文件集合与 implementation notes 一致）"；T05 AC 末条同）；T07 AC 末条反向断言"本 ticket 是本次变更中**唯一**编辑专家定义集的 ticket"。
- **V3-R3-3 的专家定义集侧已闭合**：T07 新增第四类边界句子「**台账写入权范围**（专家仅可写自身被派发 ticket 的区段；门禁记录行不可写）」+ AC「至少一个文件的边界段含'仅可写自身被派发 ticket 的区段'语义（闭合 V3-R3-3）」。spec 侧同步：`doc-config-governance` R4 第 4 类句子、`progress-observability` R3/AC8、`V3-R3-3` 的验证阶段改为"Phase 3（承载专家定义集改动的 ticket 完成后）" —— **阻塞序倒置已消除**（AC 不再要求 T03/T05 完成 T07 的产物）。

### B3 —— ✅ **已修复**

- `T05 Blocked by: T03, T04`（实测契约第 190 行）✅。
- 契约 §0 新增**文件归属表** + **14 条 blocking edges 清单表**（含"`T05 → T07` **不是**一条边"的显式注）✅。
- **不变式独立复核**（我按各 ticket 的 implementation notes 重建了真实文件集合，逐文件检查是否可能并发）：`AGENTS.md` {T01,T02,T03,T04,T05}、`WORKFLOW.md` {T01,T02,T03,T04,T05} 均为**链式递增**；`README.md` {T01}；`config.yaml` {T03,T04,T06} 链式；`.superpowers/sdd/progress.md` 与 `task-brief-template.md` {T03,T05} 链式；`.superpowers/progress.md` {T05}；`.opencode/agents/*.md` {T07}；两份 `sdd/SKILL.md` {T08} → **任何时刻不存在两张未完成 ticket 编辑同一文件** ✅ 不变式成立。
- 残留（不破坏不变式）：§0 的归属表**概括不准**——漏列 T01 的 `README.md` 与 T04 的 `openspec/config.yaml`（见 §7 勘误第 6 项）。
- 依赖图已重画为 T04 → {T05, T06, T07} → T08 → T09；与边表一致（图为传递简化的主干图，见 §6 💭-2）。

### B4 —— ✅ **已修复**（本 change 内落点合法）

- **词汇表实测**（`docs/glossary.md:22-26`）：`<revision>` 现为"取关键文档集（路由与规则文档 + 流程执行文档 + 本词汇表）内容哈希的短前缀。**不依赖 git**：即使所在仓库有 git 历史也不取提交号。关键文档集任一文件缺失或不可读时，回退为字面量 `nogit`。" —— 与 `design.md` §4.2（第 314–318 行）、`progress-observability` R2 三处**语义一致**，"无 git 历史即 `nogit`"的表述**已清零**（全仓 grep 仅命中新措辞）。
- **"不新增术语"实测**：glossary 条目集合与 rev1 完全一致（20 条，workpad / 单一权威状态 / workpad 环境戳 / reconcile-before-dispatch / reconcile 基准哈希 / drift / blocked / attempt / 微调回流 / 推倒重来 / gate / gate fatal / gate advisory / 门禁超时预算 / preflight / Validation Matrix / Definition of Done / Confusions 段 / 审查意见表态 / SPEC 优先）✅ 仅该条目该句被改。
- **落点合法性**：`tasks.md` §8 与 `proposal.md:217-222` 的"不再修改"均改为"除本 change 已授权的单条受控澄清外不改" ✅ 自相矛盾已消解；`design.md` 新增「受控修订记录」（修订前后原文、为什么必须改、授权来源、范围限制、连带消解）✅ 可审计。
- 词表与 spec 的"字面一致"精度问题（"短前缀" vs "前 12 位"）见 §6 💭-3（不阻断）。

### B5 —— ✅ **已修复**

- `design.md` 新增「补充裁决 问题 8」**真值表**：`artifacts.spec.*` = 变更局部规约目录；新增「共享规约」条目 = 共享规约目录；`artifacts.contract.*` = 变更局部契约文件**含 `.md`**；两份报告 = 变更局部文件（并注明 Phase 3 须先补齐执行文档的两条报告路径）✅。
- **与 `WORKFLOW.md:119` 现状一致性核对**：真值表判 `artifacts.spec` = 变更局部规约目录，`WORKFLOW.md:119` 实测为 `` `openspec/changes/{name}/specs/` — 规约 `` ✅ **一致**（原 proposal P3 的错误指代被裁定为"`openspec/specs/` 是共享规约目录、不是 Phase 1 产物落点"）。
- 判据改为"执行文档产物段 ↔ 契约 implementation notes 逐条比对，无对照物项 = 0"（`doc-config-governance` R3.3 + `V4-R3-2` + T06 AC）✅；对照物补齐工作移交 **T04**（T04 notes 明写补齐 Phase 2/Phase 4 产物路径；T06 只读 `WORKFLOW.md`），T06 `Blocked by: T04` ✅ 顺序正确。
- `proposal.md:34` 已加**勘误注**（dated、指向 design 问题 8、不改原断言文字、不改范围）✅。
- 残留：**新增的"共享规约条目"在执行文档产物段仍无对照物**（`WORKFLOW.md` 全文不含 `openspec/specs/`；Phase 5 产物段只写"specs/ 已同步"），而 `doc-config-governance` R3.3 明文要求"以执行文档的产物段为对照物"→ 见 §7 勘误第 5 项（一行，指派 T04 补齐或对齐 R3.3/`V4-R3-2` 的对照物来源）。

### B6 —— ✅ **已修复**

- T08 新增「**运行前提与降级条件**」段：明确两支判据（授权且同步 ⇒ AC 逐条判真；未授权 ⇒ **降级 advisory、不判不通过**），并把四项降级要求写死（① 报告显式声明"运行时副本未同步 ⇒ 本变更在运行时不生效（死文档状态）"② 台账门禁记录行/进度条目记录结论与未授权事实 ③ T09 与 DoD 标注降级处理 ④ 遗留风险移交 Phase 5 与下一 change），末尾"禁止以'未授权'为由静默跳过（既不得伪造同步，也不得当成已完成）"✅。
- 首条 AC 即"**路径判定（先判定走哪一支）**"，未授权时 AC 1–7 记"不适用"、不记"不通过" ✅ **两种情形下均可判定**。
- spec 侧闭环：`doc-config-governance` R6 新增「未获授权时的降级条件（失败分支）」四条 + AC8；`progress-observability` 无冲突；`tasks.md` §6 加"未授权时按降级条件执行并显式记录" ✅。
- **T09 与 5 份规约 DoD 的降级标注**：T09 AC 已含"未获用户授权时按 T08 的降级条件处理并显式记录"；`doc-config-governance` DoD 第 141 行含该标注 ✅。
- 唯一残留漏洞：降级支**未要求"先向用户请求授权"** → 见 §7 勘误第 3 项（否则"从未询问"可被洗成"未授权"降级）。

## §2 是否引入新的 blocking

**无。** 我按 rev1 同一门槛（使某条 fatal 判据/AC 不可判定、或使本 change 无法通过自身门禁、或违反 ADR）逐项检验了 rev2 的全部改动，未发现满足 blocking 门槛的新问题。新引入/新暴露的 7 项均为**文本对齐级**（§7），单条影响范围 ≤ 一行，均不改变任何判据的通过/不通过结果。

已专门核对的两类高风险"修复带来的新问题"：
- **B3 的文件归属表与 14 条边 vs 各 ticket 的 AC 自洽性**：边集合与 AC 一致（T06 的"文件集合仅 `openspec/config.yaml`"、T07 的"唯一编辑专家定义集"、T03/T05 的"未编辑专家文件"均与边表相容）✅；归属表本身概括不准（§7 勘误 6）。
- **B5 的真值表 vs `WORKFLOW.md:119` 现状**：一致 ✅；但新增条目缺对照物（§7 勘误 5）。

## §3 non-blocking + N7 处理情况

| 项 | 裁定 | 实测证据 |
|---|---|---|
| N1（R4.4 措辞 vs V4-12） | ✅ 已处理 | `gate-quality` R4 第 4 条改为"规约集中**至少一份**（承载该改动的 capability）DoD 必须含…其余以引用覆盖"；`V2-R4-2` 判据同步；`doc-config-governance` R6 + `V4-R6-2` + AC + DoD 全改为"至少一份"。实测：含"运行时副本已同步"条的 DoD = **1/5（`doc-config-governance`）**，正是"至少一份"要求 |
| N2（per-ticket timeout 范围） | ✅ 已处理 | `doc-config-governance` R3 第 4 条改为"**仅逐 ticket 推进的阶段（如 Phase 3）**另需 per-ticket timeout"；`V4-R3-3` 同步；`gate-quality` R3 与 T06 AC 一致 |
| N3（判据过于字面） | ✅ 已处理（**我实跑验证**） | 允许清单法实测：在四处位置按"数字 + 个 + 20 字符内出现'技能'"扫描 → **全部 4 处命中且均为清单外**：`AGENTS.md:312`（`19 个内嵌技能`）、`WORKFLOW.md:374`（`19 个流水线技能`）、`README.md:83`（`19 个流水线技能`）、`~/.zcode/skills/sdd/SKILL.md:28`（`19 个方法论技能`）。**声明的四种漂移形态全部可捕获**（三处不同文本 + 字面 `19 个技能` 形态，后者存在于判据范围外的 `UPSTREAM.md:3`/`ADR-0003:9`，若纳入扫描同样命中）。反向验证：`技能在前数字在后`、英文 `N skills`、`共计/总计 N 个` 三类写法在本仓库命中数 = 0，说明判据对该语料无漏检；允许清单三元素可完整表达合法的口径句 |
| N5（per-ticket 与粒度不匹配） | ✅ 已处理 | `gate-quality` R3 新增"per-ticket 预算可按 ticket 覆盖（默认值为下限，覆盖值必须有声明位置）"；design §3.2 + 问题 11 同步；契约声明位置见 §7 勘误 4；T05/T07/T08 各声明 **90 min** 且给出理由 |
| N8（依赖图歧义） | ✅ 已处理 | 依赖图重画为 T04 → {T05, T06, T07} → T08 → T09，并加显式注"`T05 → T07` **不是**一条边（T07 阻塞集为 {T03, T04}）"；残留画像精度问题见 §6 💭-2 |
| N9（去重 AC 缺失） | ✅ 已处理 | T01 新增 2 条 AC（`AGENTS.md` 不含逐阶段步骤清单；`WORKFLOW.md` 不含门禁分级结论表与专家/技能清单副本）；`doc-config-governance` R1 增"去重是硬要求"三分支 + AC1；`V4-R1-1` 判据扩展；事实清单 3 → **7 项**（阶段数/阶段名/阶段执行细节/专家数/技能数/门禁分级/超时值），`V4-R1-2` 同步 |
| N10（G1 空产物集门禁） | ✅ 已处理 | `design.md` §3.2 表**已移除 G1 行**，改为脚注"Phase 1 不单设门禁，验收由 G2 承担"+ 理由；全仓 grep `G1` = **0 处**；`gate-quality` R2 增"不存在'无被审产物集'的门禁条目"纪律；`V2-R2-1` 判据增"无'被审产物集为空'的条目"；T04 AC / tasks.md 同步 |
| S1（design 强于 ADR 文本） | ✅ 已处理 | design §4.2 补三条理由（① ADR-0001 ② 一个 change 涉及两处状态、取目标项目 SHA 无法表达规则集版本 ③ 避免"有 git 用 SHA / 无 git 用哈希"双口径） |
| S2（超时数值权威落点） | ✅ 已处理 | §3.2 表头改为"**设计期默认**超时预算"，并写明"权威落点 = 执行文档；可由用户或主 Agent 调整，调整须在同一 change 内回写" |
| S5（`baseline hash` 写法） | ✅ 已处理 | §4.2 标题改为 `` `baseline-hash` ``（反引号 + 连字符） |
| S3（glossary preflight 混入路径） | ✅ 已记录处理 | design §4.2 注 + 「受控修订记录」范围限制明写"不在授权范围内，本次不动，列为遗留建议"（合理：它不构成判据冲突） |
| S4（T08 未清除冲突表述） | ✅ 已处理 | T08 notes 新增"**清除与派生关系冲突的表述**"并点名三处（"规则集只读 / 不要修改规则集目录 / 以本文件清单为准"）；T08 AC 加"副本正文无与…相冲突的表述（重点核对三处已改写）"；`doc-config-governance` R6 增"正文冲突清除"条；`V4-R6-1` 判据同步 |
| **N7（偏差登记机制）** | ✅ 已处理干净（采纳删除） | `doc-config-governance` R5 改为"技能库正文不可改写（**无**本地偏差登记）"并给出删除理由；矩阵 **12 → 11 行**，`V4-10` **已移除**（全仓无 `V4-10` 作为有效验证项的引用，仅 design 问题 9 的历史说明提到它）；**R5 仍有 `V4-R5-1` 覆盖**（技能库字节级未改 + 无偏差登记机制 + 词汇表受控修订有限），R↔V 差集为空 ✅；无任何正向残留（所有"偏差登记"命中均为"不设/删除/不存在"）；design 问题 4 + 问题 9 + 风险表 + tasks.md（4/19/30/141 行）+ 契约（83/90 行）同步登记，并加"不新增投机性机制"的核对项 ✅ |

## §4 范围与越界检查

**通过。** 以 mtime 为实测依据（本机无 git，故以文件系统时间戳与内容为准）：

| 对象 | mtime | 裁定 |
|---|---|---|
| 变更目录内 10 个文件（`.openspec.yaml` 除外） | `2026-09-14 22:48`–`23:06` | 属本 change 产物，允许改动 ✅ |
| `docs/glossary.md` | `2026-09-14 23:01:21` | **唯一仓库内仓库外改动**，与授权范围一致（单条条目单句）✅ |
| `AGENTS.md` / `WORKFLOW.md` / `README.md` | `2026-08-22 21:50/21:50/22:02` | **未被触碰** ✅ |
| `openspec/config.yaml` | `2026-08-22 21:34:47` | **未被触碰** ✅ |
| `.superpowers/progress.md` / `.superpowers/sdd/progress.md` / `.superpowers/sdd/task-brief-template.md` | 全部 `2026-08-22 21:34:47` | **未被触碰** ✅ |
| `.opencode/agents/` 12 个文件 | 全部 `2026-08-22 21:34:47`（`agents-orchestrator.md` 为 `21:45:40`） | **未被触碰** ✅ |
| `.opencode/skills/` 60 个文件 | `2026-09-01` 之后被改动的文件数 = **0** | **未被触碰** ✅ |
| `/Users/amireux/.zcode/skills/sdd/SKILL.md` | `2026-08-22 21:57:00` | **未被触碰** ✅ |
| `/Users/amireux/.agents/skills/sdd/SKILL.md` | `2026-08-22 22:05:38`；与上者 `diff` = **空** | **未被触碰**，且两份仍逐字节一致 ✅ |

结论：Phase 1 只改了 `openspec/changes/symphony-design-adoption/**` + `docs/glossary.md`（经授权的一条受控澄清），**未越界**。

## §5 两项待确认裁定的表态

**(a) `proposal.md` 的「勘误注」是否可以保留在 Phase 0 产物里？—— 可以保留，而且应当保留（不是"可以不"，是更优解）。**

- 理由 1：`proposal.md` 是**范围权威**（`glossary-and-contract-precedence` R3 的裁决优先级明列"提案 = 范围权威"）。若把 P3 那句错误断言（"实际是 `openspec/specs/`"）以权威口吻留在权威文档里，读者会被引向错误真值 —— 保留勘误注**降低**了这一风险。
- 理由 2：现行勘误注满足全部必要约束 ——（i）原断言文字**未被删改**（可审）；（ii）勘误注**带日期与来源**（"2026-09-14，Phase 2 质检 B5 修复"）；（iii）它**指向 `design.md` 问题 8 的裁决**，不自建第二定义点（权威真值仍只在 design/契约）；（iv）**未改动范围**（A–F 条款、Impact Analysis 均未变）。
- 理由 3：改为"只记在 `design.md`"反而更差 —— 会给读者留下一个"权威文档里有错误真值、纠正只藏在设计说明里"的陷阱，且与 `design.md` 问题 8 的"连带修正：提案 P3 处已加勘误注"自相矛盾。
- 附加建议（非必填）：可在勘误注末加一句"本注记不改变提案的范围与条款"，使"不改范围"成为**显式**声明而非读者推断。

**(b) T08 的降级条款是否构成边界里禁止的「带阻塞项放行」？—— 不构成。**

- 判据 1（"阻塞项"的定义）：阻塞项 = 计划中**未解决且必须修复**的缺陷。"用户是否授权"是**外部事实**，不是计划缺陷；两种情形都已被赋予**确定的判定与产出**（授权支逐条判真；未授权支四项必产），因此计划层面没有未决项。
- 判据 2（"放行"的实质）：禁止"带阻塞项放行"是为了防止"看起来合规"。而该降级支要求的披露**强于普通 advisory**：报告须写明"运行时副本未同步 ⇒ **本变更在运行时不生效（死文档状态）**"、台账须记录结论与未授权事实、T09 与 DoD 须标注、风险须移交下一 change；并明文"不得伪造同步，不得当成已完成"。这不可能伪造成成功。
- 判据 3（与"不干活"边界的相容）：降级不改变任何 ticket 的归属与依赖，不需要裁判代为实现，也不放宽任何 fatal 判据（它把该条从 fatal 降为 advisory，正是 `gate-quality` R2 已定义的 advisory 语义）。
- **保留意见（须随勘误第 3 项一并落实）**：降级支必须**以"已向用户请求授权且未获授权"为前提**，并把请求动作与结论记入台账。否则"从未询问用户"可被洗成"未授权"→ 那就**会**变成一种带手续的静默跳过，从"不构成"转为"构成"。补上这一句后，本条无保留通过。

## §6 第 7 项风险的裁定（章节存在性的判定方式）

**实测**：5 份规约**各只有 1 处行首标题**（`^## Validation Matrix` = 1/1/1/1/1，`^## Definition of Done` = 1/1/1/1/1）；但 `gate-quality` 自身的**子串出现 3/3 次** —— 第 63、77 行（R4 正文以反引号给出两个标题名）、第 88 行（R5 正文引用了标题名）。→ 朴素"全文子串搜索标题"的实现会把 R4/R5 的说明文字当成章节。

**裁定：应在**本 change 内**加固判据（一行），并同时移交 Phase 3/4 作为实现注意事项。** 理由：

1. 该判据是**本 change 新引入的 fatal 机械核对项**（`V2-R4-1` / `V2-R4-2` 与 R5 第 1 项），其"判定方式"必须精确到可复现 —— 本 change 的全部价值建立在"可机械核对"上；
2. 失效模式是**假通过**（若某份规约将来缺失真实章节，而恰在其正文提到该标题名，就会被判为"存在"）—— 属最危险的一类；
3. 成本为一行：在 R4/R5（或 `V2-R4-1`/`V2-R4-2` 的"验证方式"列）写明"章节存在性判定**必须行首锚定**（`^## <标题>$`，且每份规约各出现恰好 1 次），**不得**用全文子串搜索"；
4. 当前 5 份规约无现实风险（行首命中数均为 1），故**不判 blocking** —— 见 §7 勘误第 2 项。
5. 移交项（不属本 change 内容）：Phase 3 把"行首锚定"写进 spec 模板规范段（规则文档 Phase 1 段 / 执行文档 Phase 1 步骤段）；Phase 4 的 Spec 轴按"行首锚定"核对。

## §6.1 残留建议（💭，不阻断放行，亦不列入勘误）

- **💭-1（Seam A 论证，rev1 遗留）**：`design.md` §1.2 的"两个真实 adapter"（文档 adapter / 运行时 adapter）实为**同一执行者（主 Agent）**的两种载体，严格说不构成两个独立 adapter。但 seam 成立的结论不依赖该论证（删除测试独立成立：删除协议后散落为 ≥12 个浅点），故**不改**，仅记录。
- **💭-2（依赖图精度）**：§0 的图是**传递简化的主干图**（未画 T01→T03、T03→T05、T03→T07 等边），而边表是完备的（14 条）。建议在注中加一句"图为传递简化，阻塞判定以边表为准"，避免读者把图当完备关系。**判定以边表为准**，故不改。
- **💭-3（"字面一致"的精度）**：`progress-observability` AC4 与 Test Strategy 3 要求 `revision` 规则在词汇表与台账模板填写说明两处**字面一致**（逐字符比对"关键句"）。词汇表现写"内容哈希的**短前缀**"，而 spec 与设计说明写"**前 12 位**小写十六进制"；若 T05 的模板按后者措辞，逐字符比对会判"不一致"。建议 T05 在 AC 中写明"revision 句**逐字复制词汇表该句**，算法细节另注来源（设计说明 §4.2）"。不阻断（`V3-R2-1`/`V3-R2-2` 的判据不要求逐字符同类）。
- **💭-4（计数措辞）**：`doc-config-governance` Test Strategy 2 的"实测基线…**四种形态各不相同**"与实测不符 —— 判据范围内是 **3 种不同文本、4 个位置**（`19 个内嵌技能` / `19 个流水线技能` ×2 / `19 个方法论技能`）；第 4 种形态（字面 `19 个技能`）存在于判据范围外的 `UPSTREAM.md:3` 与 `ADR-0003:9`（`tasks.md:28` 即按"四种形态含字面形态"表述，两处口径可统一）。建议统一为"三种文本形态（范围外另有字面形态）"。不阻断（`V4-R2-1` 的允许清单法判据本身经实跑有效，见 §3-N3）。
- **💭-5（glossary 就地标记）**：`docs/glossary.md` 的该条目未就地标注"本条经受控澄清"，记录只在 `design.md` §受控修订记录。可选：在该条目加一行"（经受控澄清，见本次 change 的设计说明）"。不阻断（现行文本自洽，且 design 已记录）。
- **💭-6（T09 产出未列入落地清单）**：T09 的产出（change 目录下的验收记录）"命名与位置由 Phase 3 依项目惯例确定"，未进入任何 ticket 的落地文件清单；而 G3 的被审产物集 = "契约中各 ticket 的落地文件清单去重" → 该产物不在 G3 的哈希覆盖内。建议 T09 的 implementation notes 直接给出产出路径（使 G3 的覆盖集完备）。不阻断（不影响任何判据）。

## §7 放行前勘误清单（7 项，必填；合计 ≤ 10 行；不改变任何判据语义与范围）

> 结构约束说明：G2 pass 之后，`规约集 + 契约 + 设计说明` 即成为基准哈希的被审产物集，**任何后续改动都会触发 drift**。因此下列必须**在计算 G2 基准哈希之前**落实；本文逐项给出"改哪一行 + 改成什么 + 判据"，落实后无需重跑全量质检，按 §7 自核即可。

| # | 位置 | 现状（实测） | 应改为 | 判据 |
|---|---|---|---|---|
| 1 | `specs/gate-quality/spec.md:86`（R5 导语） | "前三项任一不过即 fatal 不通过" | "**前两项**任一不过即 fatal 不通过" | 与其自身第 3 项（"不一致项按 advisory 记录"）、AC7（"前两项为 fatal"）、`V2-X-1`（advisory）、`glossary-and-contract-precedence` R2（advisory）一致 |
| 2 | `specs/gate-quality/spec.md:61`/`R4` 与 `V2-R4-1`/`V2-R4-2` 的"验证方式"列 | 只写"逐文件核对" | 补"章节存在性判定必须**行首锚定**（`^## <标题>$`，每份恰好 1 次），不得用全文子串搜索" | §6 的假通过风险；实测 gate-quality 子串 3 次 |
| 3 | `execution-contract.md:303-310`（T08 降级支） | 未要求先请求授权；首条 AC 用"AC 1–7"指代未编号条目 | ① 降级支加前置条件"必须先向用户请求授权，请求动作与结论须记入台账"；② "AC 1–7"改为按条目文本引用（如"本文列出的同步类 AC"） | §5(b) 的保留意见；AC 未编号 → "AC 1–7"不可机械核对 |
| 4 | `execution-contract.md:196/257/291`（3 处 `per-ticket 超时预算声明` 行） | 声明行独立于 implementation notes 块 | 二选一：① 把该行并入对应 ticket 的 implementation notes 块；② 把 `specs/gate-quality/spec.md:55` 与 `design.md:218/487` 的"（契约的 implementation notes）"改为"（契约 ticket 正文中的声明行）" | R3 与 design 都要求覆盖值的声明位置 = implementation notes，现状位置不匹配 → `V2-R3-1` 的"含 per-ticket 覆盖规则与声明位置"可能被判无声明位置 |
| 5 | `execution-contract.md:168`（T04 notes）/ `specs/doc-config-governance/spec.md:50`（R3.3） | T04 只被指派补齐两份**报告**路径；共享规约条目在执行文档产物段**无对照物**（`WORKFLOW.md` 全文不含 `openspec/specs/`） | 二选一：① T04 notes 增一句"并在 Phase 5 产物段写出**共享规约目录**的完整路径（作为新增配置条目的对照物）"；② R3.3 与 `V4-R3-2` 的对照物来源统一为"执行文档产物段 **或** 契约 implementation notes" | 消解 R3.3（"以执行文档的产物段为对照物"）与现状的冲突，及 T06 AC"无对照物项 = 0"对自指对照物的依赖 |
| 6 | `execution-contract.md:31-37`（§0 归属表） | T01/T02/T03/T04 行只写 `AGENTS.md` + `WORKFLOW.md`（+ T03 的额外项） | T01 补 `README.md`；T04 补 `openspec/config.yaml`（并注明与 T06 的先后关系） | 该表是"文件不相交"不变式的**规范来源**（§0 末条："文件集合划分见 §0 的表"）；不变式本身经逐文件复核成立，但表须与各 ticket 的 notes 一致 |
| 7 | `execution-contract.md:167`（T04 notes） | "Phase 2 检查清单加**三项**机械核对项（Validation Matrix / DoD 格式、R↔V 覆盖差集为空、规约集内不得出现路径与代码片段）" | 改为"**四项**"（与 T04 AC 第 5 条"四项核对项…均 fatal"一致）；或反向把 AC 改为三项并注明 VM/DoD 合为一项 | 同一 ticket 内 notes 与 AC 的计数必须一致（T04 是把该清单写进规则层的施行者） |

**落实后的自核方式**：勘误 1、2、6、7 用 `grep` 逐字比对；勘误 3、4、5 用"该 ticket 的 notes 是否含该句 / 该声明行位置"核对。**这 7 处均不涉及新增/删除 Requirement、验证项、ticket、边或范围条款**。

## §8 回归验证的结论与放行判定

- **6 项 blocking：全部已修复**（B1 的差集判据由我独立实跑复算，见 §1）。
- **新增 blocking：0**。
- **8 项 non-blocking + N7：全部已处理**（S1–S5 一并处理或已按裁定记录）。
- **范围与越界：通过**（§4 的 mtime 实测）。
- **结论：`pass`**，**放行条件**为 §7 的 7 项勘误在计算 G2 基准哈希之前落实；落实后本 change 可进入 Phase 3（T01 为 frontier）。
- 若主 Agent 选择以 `return-to-phase-1` 处理这 7 项，本报告 §7 即为修复清单；我不重跑全量质检，只复核这 7 处。

### 勘误落实复核（revision 2.1）

**范围声明**：本轮**只复核 §7 的 7 项勘误 + 3 项顺带（💭-2/💭-3/💭-4）+ 两项裁定（a)(b）的落实**，未重跑全量质检、未重新审查其他内容。只做了两处"防回归"的机械复跑（R↔V 差集、矩阵完整性），用于确认勘误编辑未破坏既有结构。

**逐项复核结果（全部为实测）**

| # | 复核项 | 结果 | 实测证据 |
|---|---|---|---|
| 1 | `gate-quality` R5 导语「前三项」→「前两项」 | ✅ **已修复** | `specs/gate-quality/spec.md:86` 现为"**前两项**任一不过即 fatal 不通过（第 3 项按 advisory 记录结论）"；R5 第 3 项自身仍为 advisory，`AC7`（第 111 行）"其中前两项为 fatal"、`V2-X-1`（advisory）、`glossary-and-contract-precedence` R2（advisory）**四处口径一致**，矛盾消除 |
| 2 | 章节存在性判据行首锚定（应为 4 处） | ✅ **已修复** | 实测 **4 处**：R4 正文（第 61 行："必须**行首锚定**（`^## <标题>$`，每份规约各出现恰好 1 次），**不得**用全文子串搜索"）、R4 内统一方式段（第 77 行："适用于 R4 与 R5"）、`V2-R4-1` 通过判据列（第 139 行：`^## Validation Matrix$`）、`V2-R4-2` 通过判据列（第 140 行：`^## Definition of Done$`）。全 5 份规约**行首标题各恰好 1 次**（实测 1/1/1/1/1）；R4 格式规则仍 6 条、DoD 规则仍 4 条（未丢内容） |
| 3 | T08 降级支「先请求授权」前置 + AC 引用方式 | ✅ **已修复** | 新增「**前置动作（任何情况下都必须先做）**」：必须先向用户请求仓库外写权限并把"已请求 + 结论"记入台账，且明文"**未记录授权请求的，不得进入降级支**"；降级支改为"用户**已请求但未获授权**"；AC 重构为「授权请求前置（任何支都必须逐条满足）」+「路径判定」+「同步类 AC」×7 +「降级支 AC」+「仓库外改动」——原「AC 1–7」**已清零**（全仓 grep 无命中），改按条目文本引用，可机械核对 |
| 4 | 3 处 per-ticket 预算声明行移入 implementation notes | ✅ **已修复** | 实测：T05（第 200 行）、T07（第 260 行）、T08（第 293 行）三处声明行**均为各自 `**implementation notes**` 块的首个条目**，且措辞改为"依 `gate-quality` R3 的 per-ticket 覆盖规则**在此声明**"；原块外的独立声明行已消失；§字段与状态约定（第 364 行）仍描述"以『per-ticket 超时预算声明』行显式覆盖"，与 `gate-quality` R3"覆盖值必须有声明位置（契约的 implementation notes）"**位置匹配** |
| 5 | 「共享规约条目」对照物 | ✅ **已修复** | `doc-config-governance` R3.3 重写为"**首要对照物 = 执行文档的产物段**（契约的 implementation notes **仅作交叉核对，不得替代**）"，并点名"Phase 2 质检报告、Phase 4 审查报告、Phase 5 共享规约目录**三条路径必须全部出现在执行文档的产物段中**"；`V4-R3-2` 验证方式与通过判据同步（"首要对照物"/"三条均有执行文档侧对照物"）；T04 notes 增派"(b) **Phase 5 产物段写出共享规约目录的完整路径**"，T04 AC 增一条同名判据 ✅（对照物来源与 T04 职责闭合；`WORKFLOW.md` 现状确无 `openspec/specs/`，故该编辑是必要的） |
| 6 | §0 归属表补 T01 的 `README.md`、T04 的 `config.yaml` | ✅ **已修复** | 归属表拆行重写：T01 行 = `AGENTS.md` + `WORKFLOW.md` + **`README.md`**；T02/T03 行 = `AGENTS.md` + `WORKFLOW.md`（+ T03 另含台账模板、简报模板与 `config.yaml` 字段段）；T04 行 = `AGENTS.md` + `WORKFLOW.md` + **`openspec/config.yaml` 的 `gates:` 段**，并注明"T06 随后接手同一文件的其余修正；两张 ticket 串行，T06 被 T04 阻塞，故不并发"；实测与各 ticket 的 implementation notes **逐条一致**；不变式仍成立（`config.yaml` 编辑序 T03 → T04 → T06） |
| 7 | T04 notes「三项」→「四项」 | ✅ **已修复** | 第 170 行现为"Phase 2 检查清单加**四项**机械核对项（Validation Matrix 格式、DoD 格式、**R↔V 覆盖差集为空**、规约集内不得出现路径与代码片段）"，与 T04 AC 第 5 条"四项核对项…均 fatal"一致 |
| 8 | 💭-2 主干图加注 | ✅ **已处理** | 边表下新增「注2：上图为**传递简化的主干图**（未画 T01→T03、T03→T05、T03→T07 等传递边）。**阻塞判定以边表为准**，图仅用于速读。」（注1 的"`T05 → T07` 不是一条边"保留）；与边表无冲突 |
| 9 | 💭-3 T05 AC 补 revision 逐字复制说明 | ✅ **已处理** | T05 AC 第 1 条新增"**`revision` 的说明句须逐字复制词汇表该句**（逐字符一致），算法细节另注来源（设计说明 §4.2）—— 避免 `progress-observability` AC4 / Test Strategy 3 的『字面一致』核对因措辞差异判不一致" ✅ 该 AC 与本 change 的 `AC4` 判据闭合 |
| 10 | 💭-4 doc-config 实测基线改为 3 形态 / 4 位置 | ✅ **已处理** | Test Strategy 2（第 111 行）现为"判据范围内为 **3 种文本形态、4 个位置** —— `19 个内嵌技能`（规则文档）/ `19 个流水线技能`（执行文档、引导文档，共 2 处）/ `19 个方法论技能`（运行时协议）；字面形态 `19 个技能` 出现于**判据范围外**的技能库同步记录与决策记录集" —— 与我的实测（3 形态 / 4 位置 / 第 4 形态在范围外）**完全一致** |
| — | 裁定 (a)：proposal 勘误注保留并补"不改变范围与条款" | ✅ **已落实** | `proposal.md:223` 新增"**本注记不改变提案的范围与条款** —— A–F 条款、Capabilities 表与 Impact Analysis 均逐字未变；它只更正一句错误真值…并记录一处经授权的单条词汇表澄清" ✅ |
| — | 裁定 (b)：T08 降级支加"先请求授权并记录"前置 | ✅ **已落实** | 同第 3 项（前置动作 + AC「授权请求前置」）✅ 保留意见已消解 |

**勘误编辑后的防回归机械复跑（确认未破坏既有结构）**
- R↔V 差集：5/5 仍为**空**；矩阵行数仍为 **13/11/11/11/10 = 56**；列数 **6/6/6/6/6**；无重复 ID；DoD 三条固定项与"至少一份运行时副本同步条"仍在。
- 契约：ticket 数 **9**、`attempt` 覆盖 **9/9**、边表仍为"**共 14 条边**"且与图注一致（T05 阻塞集 {T03,T04}、T06 {T04}、T07 {T03,T04}、T08 {T04,T05,T06,T07}）。

**是否引入新的 blocking —— 无。** 逐项检验后，本轮新出现两处**非阻断**的文本残留（均不影响任何判据的通过/不通过语义）：
- **🟡R-1（`gate-quality` 的示例数字过期）**：新增的锚定说明使该文件**子串出现次数从 3 变为 4**（`## Validation Matrix` 与 `## Definition of Done` 各 4 次：真实行首标题 1 + R4 正文 1 + R5 正文 1 + `V2-R4-x` 判据列 1），而第 77 行与 `V2-R4-1` 判据列的括号里仍写"共 **3 处**"。**裁定：可原样保留** —— 可判定的判据是"行首锚定、每份恰好 1 次、不得全文子串搜索"（实测 5/5 = 1 次，精确无误），该数字仅为说明性举例，不改任何判定结果。若主 Agent 愿意在计算哈希前顺手改一次，可把两处"3 处"改为"4 处（含本判据列自身）"或删去具数、改为"多于 1 处"；**不改亦可放行**。
- **💭R-2（T06 AC 的对照物措辞仍为"或"）**：T06 AC 第 3 条仍写"执行文档产物段**或**契约 implementation notes"，而 `doc-config-governance` R3.3 已收紧为"契约 notes 仅交叉核对、**不得替代**"。**裁定：可原样保留** —— 规则层（R3.3）已精确，且 T04 已保证三条路径全部进入执行文档产物段，T06 的较弱判据必然被更强的规则覆盖，不会产生错误结论。若顺手修，可把"或"改为"（首要 = 执行文档产物段）"。
- 💭 观察（不影响本轮结论）：§0 归属表未列 T03 的 `docs/glossary.md`（该文件仅 T03 触及、T02 明写"不改"，故不变式仍成立、无并发风险），可在表中补一格以使表与 notes 完全对齐。

**越界检查 —— 通过（mtime 实测）**

| 对象 | mtime | 裁定 |
|---|---|---|
| 本轮被改的变更目录文件 | `specs/gate-quality/spec.md` 23:12:22、`proposal.md` 23:13:15、`specs/doc-config-governance/spec.md` 23:13:18、`execution-contract.md` 23:13:20 | 全部在 `openspec/changes/symphony-design-adoption/**` 内 ✅ |
| 未被本轮触碰的变更目录文件 | `design.md` 23:02:18、`specs/state-machine-semantics/spec.md` 23:02:36、`specs/progress-observability/spec.md` 23:03:04、`specs/glossary-and-contract-precedence/spec.md` 23:03:34、`tasks.md` 23:05:39 | 无需改动即可满足 7 项勘误（勘误 1/2 落在 gate-quality、3/4/6/7 与 💭-2/3 落在契约、5 落在 doc-config + 契约、💭-4 落在 doc-config），说明**勘误范围被严格限制** ✅ |
| **`qc-report.md`** | **23:11:35**（= 我上一轮的写入时间，**早于** Phase 1 的全部本轮编辑 23:12–23:13） | **未被 Phase 1 改动** ✅（裁判报告未被人为触碰） |
| `docs/glossary.md` | 23:01:21（上一轮已核的可授权单条修订，本轮未再改动） | ✅ 无新增改动 |
| 实现文件 | `AGENTS.md`/`WORKFLOW.md` 08-22 21:50、`README.md` 08-22 22:02、`openspec/config.yaml` 08-22 21:34、`.superpowers/**`×3 全部 08-22 21:34、`.opencode/agents/**` 11 个 08-22 21:34 + 1 个 08-22 21:45 | **全部未被触碰**（mtime 仍为 08-22）✅ |
| `.opencode/skills/` | 60 个文件中 `2026-09-01` 之后被改动的 = **0** | ✅ |
| 两份运行时副本 `sdd/SKILL.md` | `~/.zcode` 08-22 21:57 / `~/.agents` 08-22 22:05 | **未被触碰** ✅ |

> 备注（审计观察，不影响结论）：本轮扫描时发现 change 目录内出现一个新文件 `workpad.md`（mtime **23:14:40**，晚于我的 pass 时间 23:11:35，且非本裁判创建）—— 属主 Agent 侧的动作，**位于 change 目录内**，故不构成越界；它不在本次复核范围（Phase 1 产物）内，我不对其内容作评判。仅提示一点供主 Agent 自核：`design.md` §1.4 的资产角色名表把"台账模板"定为 `.superpowers/sdd/progress.md`、"台账总表"定为 `.superpowers/progress.md`，但**未声明每个 change 的台账实例落在何处**；若 `workpad.md` 即该实例，建议在规则层补一句其位置口径（一行，属 Phase 3 的落地范围，不影响本 change 的 G2 放行）。

**结论（revision 2.1）：`pass`。** 7 项勘误**全部已修复**，3 项顺带（💭-2/3/4）**全部已处理**，两项裁定 (a)(b) **均已落实**；未引入新的 blocking；未越界（qc-report.md 未被改、实现文件 mtime 仍为 08-22）。两处非阻断残留（🟡R-1、💭R-2）**可原样保留放行**，仅在主 Agent 计算 G2 基准哈希**之前**顺手修才需动手（哈希写入后不得再改，否则触发 drift）。**本 change 可进入 Phase 3，frontier = T01。**

---

# G2 重过（revision 后 · 规约集回写版）

**本轮范围**：Phase 4 裁定「走乙」（在本 change 内回写规约集措辞）后，**重过 G2 门禁**。核心义务是补齐上一轮遗留的**门禁完整性缺口**：上一轮（rev2/rev2.1）明写"未重跑全量质检"，因此 5 份规约中标「Phase 2 / `project-manager-senior`」的 Validation Matrix 行**从未被 Phase 2 逐行执行过**（实际由 Phase 3 的 T09 代跑）。本轮由我**亲自逐行实跑**并给出逐行实测数字。**不采信** `integration-acceptance.md` 的任何结论。

## §1 被测状态与事实基线（含一处证据可靠性说明）

| 项 | 实测 |
|---|---|
| 本轮被改文件（规约集回写） | `specs/state-machine-semantics/spec.md` 00:03:51、`specs/progress-observability/spec.md` 00:03:58、`specs/glossary-and-contract-precedence/spec.md` 00:04:12、`specs/doc-config-governance/spec.md` 00:04:52、`specs/gate-quality/spec.md` 00:06:17、`execution-contract.md` 00:06:52、`design.md` 00:06:59 —— **与声明的修改集合完全一致** |
| 本轮**未**被触碰 | `AGENTS.md` 23:41:34 / `WORKFLOW.md` 23:41:43 / `README.md` 23:18:40 / `openspec/config.yaml` 23:27:56 / `docs/glossary.md` 23:51:13 / `.superpowers/**` 23:28:xx / `CONTEXT.md` 08-22 / `docs/adr/**` 22:48 / 两份 `sdd/SKILL.md` 23:51:37+23:51:40 / `workpad.md` 23:56:05 / `qc-report.md` 23:15:11 —— 全部早于本轮窗口（00:03–00:07） |
| `.opencode/skills/` | 60 文件中 `2026-09-01` 之后被改动 = **0** |
| 运行时副本 | 两份 sha256 **同为** `7014971555b2…`、`diff` 为空；派生标记 = `8224f6692afa` = 我复算的当前 `revision`（⇒ 依 `doc-config-governance` R6 推论，本轮未改关键文档集，**无需重同步**） |
| ⚠️ 证据可靠性 | **本环境 mtime 不可靠**（该 change 自身 workpad Confusion #85 已记载：`design.md` 的 mtime 曾停滞在修复轮之前的时点）。本轮实测又现一例：`workpad.md` 的 mtime = `23:56:05`，而其内容含戳 `00:12`/`00:40` 的条目而当时墙钟仅 `00:10` —— 二者不可能同时为真。**故本轮越界结论同时以 mtime 与 sha256 双证据给出**；凡仅 mtime 不支持的归属，我在 §6 显式标注"归属不可由 mtime 判定"。 |

## §2 逐行实跑总表（门禁完整性缺口清偿证据）

**被测行数**：标「Phase 2 / `project-manager-senior`」= **42 行**；标「Phase 1（自查）+ Phase 2（复核）」= **3 行**（advisory，复核部分同跑）；共 **45 行**。
**结果：42 行中 40 行通过（40 条 fatal 中 38 条通过、2 条不通过；2 条 advisory 均已记录结论），2 行 fatal 不通过。**

### 2.1 `state-machine-semantics`（11 行 + 1 advisory）

| ID | 验证项（简） | 实测证据 | 判定 |
|---|---|---|---|
| V1-R1-1 | 协议序列唯一且完整 | `WORKFLOW.md:13` 为唯一权威节并自述"骨架**只在本节定义一次**"；序列 `preflight → reconcile → 派发` 共 7 处一致（1 定义 + 6 阶段块，阶段块自述"骨架见本文「阶段进入协议」节"= 引用）；`AGENTS.md:139` 的分级声明属**权威范围声明**（不在执行文档故非第二定义点） | ✅ 通过 |
| V1-R1-2 | 无旁路派发 | 6/6 阶段块齐备（`:176/:228/:287/:362/:433/:511` 附近）；`直接派发` 命中 **0** | ✅ 通过 |
| V1-R2-1 | reconcile 三分支 | `WORKFLOW.md:25-27` 三分支齐备，第三条明写"**按 drift 处理**"；6 阶段块均复述"三分支（相等/不等/无记录行）" | ✅ 通过 |
| V1-R3-1 | 算法确定性（含落点+溯源） | 规则层算法段 `WORKFLOW.md:44-58`（去 BOM/行尾归一/删行尾空白/末空行压缩/空文件=空串 五条 + `sha256(join(path+"\n"+h+"\n"))` 前 12 位）+ 标注"规则层内唯一定义点 = 本节，**溯源见设计说明 §4.2**"；**第三方复算实证**：我按文复算出 `revision=8224f6692afa` 与 G2 集 `31e4a6291a60`（§7） | ✅ 通过 |
| V1-R3-2 | 写入者唯一 | `AGENTS.md:73`、`WORKFLOW.md:38` 均写"**主 Agent 独占**"；12 个专家边界段含"写门禁记录"权限的文件数 = **0** | ✅ 通过 |
| V1-R3-3 | 缺哈希即门禁不成立 | 5 个 fatal 门禁的出口段均含该条目：G0 `:216`、G2 `:345`、G3 `:418`、G4 `:495`、G5 `:546`，且均带"**缺此项即该门禁不成立**" | ✅ 通过 |
| V1-R5-1 | blocked 三段式 + 禁止条款 | 简报模板 `:40-42` 三要素齐备；`WORKFLOW.md:75` 定义 + `:77` 禁止条款 + 6 阶段块各含 blocked 出口句 | ✅ 通过 |
| V1-R5-2 | blocked 不计入超时 | `WORKFLOW.md:78`、`:156` 与词汇表 `:86` 三处一致，明写"**不计入**" | ✅ 通过 |
| V1-R6-1 | 返工模式判定权四级 | `AGENTS.md:191-194` 四级齐备（裁判声明必填/主 Agent 最终/接收方无权/用户可推翻） | ✅ 通过 |
| V1-R6-2 | attempt 计数 + prompt 注入 | `WORKFLOW.md:85/88/391-392`（递增/归 1 + "不要重做已完成的调查"）+ 简报模板 `:7` + 台账模板 `:44` | ✅ 通过 |
| V1-R7-1 | attempt 进入契约 | 契约 ticket 数 **9**、`attempt: 0` 行 **9/9**；`openspec/config.yaml` 的 `contract.ticket_fields.required` 含 `attempt` | ✅ 通过 |
| V1-X-1 | 机制术语入表（advisory） | 抽查 8 个机制术语 8/8 有条目且含 `_Avoid_`；**结论记录**：新增机制词「受控澄清」无条目（受本 change 冻结范围限制，见 §8 🟡R-4） | ✅ 已记录结论 |

### 2.2 `gate-quality`（8 行 + 1 advisory）

| ID | 验证项（简） | 实测证据 | 判定 |
|---|---|---|---|
| V2-R1-1 | preflight 三项齐备 | 唯一定义 `WORKFLOW.md:124-137`（自述"本节为唯一定义点"）；6/6 阶段块各含"preflight 三项"+"**拦截并停在当前阶段**"（`:180/:232/:291/:364/:435/:513`）；"拦截并停在当前阶段"全文命中 8 | ✅ 通过 |
| V2-R1-2 | 无幽灵技能引用 | 解析 `config.yaml` `skills:` 段得 **13** 个技能名；与 `.opencode/skills/` 目录集合差集 = **空** | ✅ 通过 |
| V2-R3-1 | 超时预算齐备/可覆盖/语义正确 | `config.yaml` 8 个门禁各有 `phase_timeout`（数值或"无硬超时"），`per_ticket_timeout` **仅 G3**；`WORKFLOW.md:155/159-163` 含"报告并停下/禁止自动重试或延长/覆盖值须有声明位置（执行契约 implementation notes）" | ✅ 通过 |
| V2-R3-2 | blocked 不计入超时 | 与 `V1-R5-2` 同源、两处表述一致（交叉核对通过） | ✅ 通过 |
| V2-R4-1 | 矩阵格式合规（含锚定/ID/分级） | 5 份：列数 **6/6/6/6/6**、行首 `## Validation Matrix` **1/1/1/1/1**、ID 无重复（重复数 0）、`-X-` 行 **2/2 均 advisory**、无"人工判断"类验证方式（该词命中仅出现在禁止条款与禁止性判据自身） | ✅ 通过 |
| V2-R4-2 | DoD 格式合规 | 5 份：行首锚定 **1/1/1/1/1**；三条固定项 **3/3 × 5**；"运行时副本已同步"条 **1/5**（`doc-config-governance`）⇒ 满足"**至少一份**"且不要求其余引用 | ✅ 通过 |
| V2-R4-3 | R↔V 覆盖差集为空 | 逐份解析 ID 中段需求号与 `### R<n>` 求差集：**5/5 为空**；反向差集（引用了不存在的 R）**5/5 为空** | ✅ 通过 |
| V2-R5-1 | 规约集无路径与代码片段 | 规约集内 无代码块（``` 命中 0）、无带扩展名文件名（0）、无以 `/` 起始路径（0） | ✅ 通过 |
| V2-X-1 | 门禁术语入表（advisory） | 8 条目录级术语（gate / gate fatal / gate advisory / 门禁超时预算 / preflight / Validation Matrix / Definition of Done / 审查意见表态）**8/8 命中且含 `_Avoid_`** | ✅ 已记录结论 |

### 2.3 `progress-observability`（8 行）

| ID | 验证项（简） | 实测证据 | 判定 |
|---|---|---|---|
| V3-R1-1 | 单一 workpad 纪律 | `WORKFLOW.md:104-105`（恰好一份 / 只编辑不新建 / 禁止另发总结文件）+ 台账模板 `:5` | ✅ 通过 |
| V3-R1-2 | 开工前 reconcile 三步 | `WORKFLOW.md:112-114` 三步齐备 + 6 阶段块的台账纪律句复述三步 | ✅ 通过 |
| V3-R2-1 | 环境戳取值确定 | 台账模板 `:13-31`：三元组 + `host`/`abs-path` 取值规则 + `revision` 取值句（逐字复制词汇表，118 字）+ `nogit` 回退 + `target` 独立字段 | ✅ 通过 |
| V3-R2-2 | 不依赖 git | 模板 `:26-27`"不得以任何版本控制命令取值"+"回退与版本控制可用性无关"；全仓无"无 git 历史即取 `nogit`"表述（命中 0） | ✅ 通过 |
| **V3-R3-1** | **结构化字段 + 时间戳填写要求** | 五字段齐备 ✅；**但**①台账模板**无**时间戳四条填写要求（实测 `真实写入` / `不得晚于` / `单调` 命中 = **0 / 0 / 0**，模板仅有"⑨ 环境戳更新时机"）；②实例台账核对**不通过**：末条戳 `2026-09-15T00:40` **晚于**台账 mtime `2026-09-14T23:56:05`（且晚于实测墙钟 `00:10`），进度表存在 **3 处行序逆序**（23:13→23:12、23:31→23:29、00:12→23:52） | ❌ **不通过（fatal）** |
| V3-R3-2 | 门禁记录行含基准哈希与模式 | 模板 `:38`/`:79` 表头含 `gate-id / 被审产物集 / baseline-hash / 结论 / mode / attempt`（另含时间戳） | ✅ 通过 |
| V3-R4-1 | Confusions 段固定存在且 advisory | 模板 `:58-62`（"底部**固定存在**"+"advisory，不用于评分"）+ `### Confusions` 段实体 | ✅ 通过 |
| V3-R5-1 | 总表降级为索引（advisory） | `.superpowers/progress.md:5/11/16-17`：派生视图 + "冲突以 workpad 为准" + 新增列「门禁基准哈希」「退回模式」 | ✅ 已记录结论 |

### 2.4 `doc-config-governance`（7 行）

| ID | 验证项（简） | 实测证据 | 判定 |
|---|---|---|---|
| V4-R1-1 | 三份文档所有权 + 去重 | 权威范围段：`AGENTS.md:9`、`WORKFLOW.md:3`、`README.md:11-13`；去重实证：README 阶段小节省份 **0**、`AGENTS.md` 的 `**Steps:**` **0**、WORKFLOW 专家/技能清单副本 **0** | ✅ 通过 |
| V4-R1-2 | 同事实唯一权威落点 | `AGENTS.md:21-28` 七事实唯一落点表（阶段数/阶段名/阶段执行细节/专家数/技能数/门禁分级/超时值）+ `:48` 阶段名"引用"显式声明 | ✅ 通过 |
| **V4-R2-1** | **技能数量口径（允许清单法）** | **判据未定义"片段"提取规则 ⇒ 两种合法读法结论相反**：读法 A（贪婪/最左最长）在 `AGENTS.md` 命中 1 处跨条目片段（`24 个技能 = 19 个上游内嵌技能`）、运行时副本命中 2 处（`24 个技能（19 个上游内嵌技能`、`5 个 OpenSpec 自带技能；多文件技能`）⇒ 清单外 **3**；读法 B（"到其后第一个'技能'为止"）⇒ 清单外 **0**。另实测：`WORKFLOW.md` / `README.md` 的计数表述已清零（0/0），运行时副本 `19 个方法论技能` 残留 **0** | ❌ **不能判为通过（fatal 判据二义）** |
| V4-R3-1 | 幽灵技能清零 | `config.yaml` 五个幽灵名命中 **0**；技能名 ↔ 技能库目录差集 **空** | ✅ 通过 |
| V4-R3-2 | 产物落地位置正确 | 配置清单 **8** 条 path 逐条与执行文档产物段比对（剥离行内注释后精确比对）：`CONTEXT.md` / `docs/adr/` / `openspec/changes/{name}/specs/` / `openspec/specs/` / `…/execution-contract.md` / `…/qc-report.md` / `…/review-report.md` + `archive.path` → **不一致项 0 / 无对照物项 0**（含上轮勘误第 5 项要求的共享规约目录对照物） | ✅ 通过 |
| V4-R4-2 | 12 个专家边界段四类句子 | 逐文件扫描：门禁分级 **12/12**、blocked 三段式 **12/12**、返工模式义务或无权改判 **12/12**、台账写入权范围 **12/12** | ✅ 通过 |
| V4-R6-2 | 规则变更类 DoD 含同步条（至少一份） | 规则层要求存在（`AGENTS.md:110-` 「运行时副本是派生副本（防再漂移）」节，措辞"至少一份"+ Phase 2 作 fatal 核对）；本 change ≥1 份 DoD 含该条（`doc-config-governance` DoD） | ✅ 通过 |

### 2.5 `glossary-and-contract-precedence`（8 行 + 1 advisory）

| ID | 验证项（简） | 实测证据 | 判定 |
|---|---|---|---|
| V5-R1-1 | 词汇表顶部切分规则可判定 | `docs/glossary.md:1-12`：**三分**（`一般编程概念` 命中 2）+ 每分支判定规则（`判定规则` 命中 4）+ **受控澄清例外条款**（`受控澄清` 命中 1）；第三分落点真实（`CONTEXT.md:11` 确有「技术词汇表」段） | ✅ 通过 |
| V5-R1-2 | 领域模板未被污染 | `CONTEXT.md` 机制术语扫描：workpad/preflight/reconcile/drift/blocked/attempt/门禁/基准哈希 = **全 0**；唯一"词汇表"命中 = 「**技术词汇表**」段标题（领域侧，正当） | ✅ 通过 |
| V5-R1-3 | 词汇表未收录方法论词（advisory） | `Module`/`Interface`/`Seam`/`Adapter`/`Leverage`/`Locality`/`Implementation`/`Depth` 命中 **全 0** | ✅ 已记录结论 |
| V5-R2-2 | 检查项存在 | `WORKFLOW.md:250`（Phase 1 自查，advisory 但必须记录结论）+ `:307`（Phase 2 复核，标注 advisory）+ `AGENTS.md:100`（四项 fatal + 术语复核 advisory） | ✅ 通过 |
| V5-R3-1 | SPEC 优先条款齐备 | `AGENTS.md:122` SPEC 优先四条（超集允许/冲突禁止/同 change 回写/回写触发上游门禁作废） | ✅ 通过 |
| V5-R3-2 | 裁决优先级声明 | `AGENTS.md:131-133` 三条（规约集 > 实现 / 词汇表·决策记录集 > 单份规约用词 / 提案 = 范围权威） | ✅ 通过 |
| V5-R4-1 | 词汇表入口 | `AGENTS.md:278-285`「词汇表（机制术语的唯一定义点）」节含入口与切分指针 | ✅ 通过 |
| V5-R5-1 | 术语唯一性（语义式判据） | 写入权句：12 个专家文件 + 台账模板**逐字一致**（抽检 3/3 完全相同），与规则层为语义一致超集（该差异 workpad #110 已登记，spec 亦自述"本处只补句子"）⇒ 不一致项 0；`_Avoid_` 词扫描（规约集 + 契约）：`时间戳` 10+1、`版本号` 2、`重试次数` 1 处，**逐处语境判定为反例清单 / 禁止条款 / 字段名（正当用法）** ⇒ 违规项 **0** | ✅ 通过 |
| V5-R2-1 | 新术语 100% 入表（advisory） | 本 change 引入/改义术语入表核对：缺口 = 「受控澄清」（跨规约机制术语，无词汇表条目；受冻结范围限制本轮不可补）→ 结论已记录（§8 🟡R-4） | ✅ 已记录结论 |

### 2.6 其余行（**交叉核对**，判定归属对应角色，我不下结论）

| ID | 标注验证阶段 | 我的实测（供对应角色取用） |
|---|---|---|
| V4-R3-3 / V4-R6-1 | Phase 3 自验收 | 配置清单 `gates:` **8** 门禁（分级齐备、无空被审产物集、`per_ticket_timeout` 仅 G3）、`contract.ticket_fields` 含 `attempt`/`Status`；运行时副本派生标记+差异清单+时序/完成判据齐备 |
| V2-R2-1 / V3-R6-1 | Phase 3 自验收 | 8 门禁分级 ∈ {fatal, advisory} 且 fatal 覆盖 5 个阶段门禁；简报模板含 `attempt` + 三段式 |
| V3-R3-3 | Phase 3（专家定义集改动完成后） | 规则层写入权段 + 12 专家边界段写入权句**两侧齐备**（12/12） |
| V1-R4-1 / V2-R6-1 / V3-R1-3 / V5-R3-3 | Phase 4（Spec 轴） | drift 五步路由文本齐备；`V2-R6-1` 专家侧 **12/12 命中**且 **7** 个文件为显式"不适用（含理由+义务归属）"，判据**可机械执行**（我实跑通过）；临时改动回滚纪律 `WORKFLOW.md` 可检索；回写—drift 联动条款齐备 |
| V4-R4-1 / V4-R5-1 | Phase 4（Standards / 通用） | 三位专家文件外部技术栈关键词命中 0；技能库 60 文件 0 改动；词汇表条目 20 / `_Avoid_` 20（= 基线）+ 两次受控澄清均有授权与登记（见 §3-2） |

## §3 本轮 6 项修复逐项核实

| # | 复核项 | 判定 | 实测证据 |
|---|---|---|---|
| 1 | 🔴#2 四处措辞（`R5` 末条 / `AC7` / `V4-R5-1` / `DoD#6`） | ✅ **已修复** | 四处均改为"受控澄清**可多次**，每次须 ① 主 Agent 授权 ② 在设计说明「受控修订记录」登记 ③ 不新增术语、不改其他条目文本"；`R5` 第 4 条新增机械锚点（**条目数 / `_Avoid_` 条目数与基线 20/20 相同**）并明写"**顶部说明段不属术语条目**：其切分规则与例外条款可按 `glossary-and-contract-precedence` R1 要求补正，**不构成违规**"；`AC7` 改为"**次数不限**…每次可查到授权记录与登记"；`V4-R5-1` 判据明写"顶部说明段的补正**不构成违规**"；DoD 第 6 条改为"**次数不限**，每次均有授权 + 登记" |
| 2 | §受控修订记录登记两次 + 每次有授权来源 | ✅ **已修复** | `design.md`「受控修订记录」节：**登记 #1**（`workpad 环境戳` 的 `nogit` 触发条件）授权 = "主 Agent 路由裁决（Phase 2 退回时授予）"；**登记 #2**（顶部三分 + 例外条款）授权 = "主 Agent 在 Phase 3 期间的授权补正（授权事实记于台账），本次由 Phase 1 按 Phase 4 裁定**乙**在本节**追认登记**"；台账 `workpad.md` 行 79 记录该授权事实 ✓ 两次登记均可追溯 |
| 3 | 顺带 4 项（规约侧 🟡/💭） | ⚠️ **3 项已修复、1 项部分修复** | ① `gate-quality` R4.4 删除"无校验行"子句 → 改为"其余 capability 不承担该义务，引用与否不影响判定"，`V2-R4-2` 判据同步 → ✅；② `doc-config-governance` R6 补入"同步必须晚于规则集末次写入"与"完成判据 = 副本 `revision` **等于**规则集当前 `revision`"两条（`V4-R6-1` 判据同步）→ ✅；④ `V5-R5-1` 改语义式判据（含"正当用法除外：反例清单/禁止条款/字段名"）→ ✅；③ `progress-observability` R3 时间戳四条**已写入规约**（`:55-62`）且 `V3-R3-1` 判据同步收紧 → **但实现侧未落地**（台账模板无该四条、实例台账违例）⇒ **`V3-R3-1` fatal 不通过**（§2.3、§8 🔴N1） |
| 4 | `V2-R6-1` 扩到 12 个专家边界段且可机械执行 | ✅ **已修复** | 判据列明写"执行文档 Phase 3 步骤段 **+ 12 个专家定义文件的边界段**"并给出四形态与数量（2 表态方 + 1 条件式 + 2 出意见/核对方 + **7 显式不适用**）；**我实跑**：12/12 文件命中（四类关键词全 12/12），显式"不适用"文件数 = **7** ✅ 与判据声明一致、可机械执行（该行归 Phase 4，我仅交叉核对） |
| 5 | 契约 4 条结构不可满足的 AC | ✅ **已修复** | **归属闭包**：T02 AC 改为"除经受控澄清的条目与顶部说明段外…未被增删（注：其后另经受控澄清「顶部三分+例外条款」，已授权并登记于「受控修订记录 #2」——本 AC 只判'无未授权/未登记的改动'，不要求文件字节不变）"；**权限闭包**：T08 同步类 AC 改为"规则集侧该条**已由授权补正轮交付**，本 ticket **只负责核对其存在**；本 ticket 不改规则集（§0 归属 = 仅两份副本）"；**写入权闭包**：T09 改为"写入者**仅主 Agent** ⇒ 本 AC 的合规动作是**提请主 Agent 写入**并交付可直接取用的行内容 + 独立复算的 `baseline-hash`；判据 = 已提请 + 内容与复算值齐备"（另 `What it delivers` 与演练段同步改写） |
| 6 | 回归自检 | ✅ **全部通过** | 见 §5 |

## §4 「字面互斥是否真正消除」—— 我的独立判断：**是**

不看措辞是否变了，只看**两条 fatal 判据能否同时被满足**：

1. **`V5-R1-1` 的强制内容已实测存在**：词汇表顶部现含三分（`一般编程概念` ×2）、每分支判定规则（`判定规则` ×4）、受控澄清例外条款（`受控澄清` ×1）⇒ 该 fatal 判据**满足**（不再像 rev1 那样指向不存在的内容）。
2. **`V4-R5-1` 不再对"顶部说明段"设限**：其判据明写"**顶部说明段的补正不构成违规**（其内容由 `glossary-and-contract-precedence` R1 / `V5-R1-1` 强制要求）"，且把可机械核对的锚点从"全文改动仅限该句"改为"**术语条目数 20 / `_Avoid_` 条目数 20 与基线相同**"。
3. **锚点实测成立**：`grep -cE '^\*\*[^*]+\*\*:' docs/glossary.md` = **20**、`grep -c '_Avoid_'` = **20**，与基线一致；术语条目正文（第 13 行起）未增删（我逐条比对条目清单与 rev1 记录一致）。
4. **`AC7` / `DoD#6` 已去掉次数上限**（"**次数不限**，每次须授权 + 登记"）⇒ 四次同源措辞与 `V5-R1-1` **不再互斥**：顶部补正被豁免、条目数锚点保持、次数不设上限。
5. **残余（非互斥）**：`glossary-and-contract-precedence` 的 Implementation Notes 仍写"接受**一次**受控澄清"——属描述性文字、**无任何验证行**覆盖它，不构成判据冲突（见 §8 🟡R-3，建议顺手改为"可多次（本 change 共两次）"）。

**结论：互斥已真正消除**（不是"矛盾被转移"）：四条同源措辞 + 对方判据 + 机械锚点四者现在自洽。

## §5 回归自检（实测）

| 项 | 期望 | 实测 | 判定 |
|---|---|---|---|
| 矩阵行数（5 份） | 13/11/11/11/10 = 56 | **13/11/11/11/10 = 56** | ✅ |
| R↔V 差集 | 5/5 空 | **5/5 空**（正反向均空） | ✅ |
| 列数 | 6 | **6/6/6/6/6** | ✅ |
| 行首锚定 `## Validation Matrix` / `## Definition of Done` | 各 1 | **各 1**（5/5） | ✅ |
| DoD 三条固定项 | 5/5 齐备 | **3/3 × 5** | ✅ |
| ID 全局唯一 | 无重复 | 重复 **0**；`-X-` 2 行均 advisory | ✅ |
| 契约 tickets / attempt / 边 | 9 / 9-9 / 14 | **9 / 9-9 / 14**（边表实测 14，与"共 14 条边"一致） | ✅ |
| 规约集无路径/代码片段 | 0 | 0 | ✅ |
| 残留（非判据） | — | `gate-quality` 判据自称"全文含 3 处"标题名，实测子串 **4** 处（行首仍 1）⇒ 上轮 🟡R-1 **仍在**（不改判据语义，见 §8） | 🟡 |

## §6 越界检查（mtime + sha256 双证据）

| 对象 | mtime | sha256（前 12） | 裁定 |
|---|---|---|---|
| 本轮应改：5 份 spec + `design.md` + `execution-contract.md` | 00:03:51–00:06:59 | — | ✅ 与声明一致 |
| `AGENTS.md` / `WORKFLOW.md` / `README.md` / `openspec/config.yaml` / `docs/glossary.md` | 23:41:34 / 23:41:43 / 23:18:40 / 23:27:56 / 23:51:13 | `a44b5dd9980b` / `913ac1e6d6a4` / `a2af6f5e2a5e` / `f299b5dc834f` / `029199e9f575` | ✅ **未被本轮触碰**（均早于 00:03，且哈希与工作记载逐条一致） |
| `.superpowers/**`（3 文件） | 23:28:18 / 23:28:44 / 23:28:30 | `fb22b41386b4` / `71dff7dafd23` / `f0653623833e` | ✅ 未被本轮触碰 |
| `CONTEXT.md` / `docs/adr/**` | 08-22 21:34 / 22:48 | `a199e64712bd` / `e4dcd6ed88b3` | ✅ 未被本轮触碰 |
| 两份 `sdd/SKILL.md` | 23:51:37 / 23:51:40 | `7014971555b2`（两份相同） | ✅ 未被本轮触碰；`diff` 空、派生标记 = 当前 `revision` |
| `workpad.md` | 23:56:05 | `a562f2d88106` | ✅ 未被本轮触碰（内容含未来戳一事另行记录） |
| **`qc-report.md`（本报告）** | **23:15:11** | **`9ac2b583aa75`** | ✅ **未被 Phase 1/其他角色改动**（= 我上一轮的末次写入时刻）。**读法说明**：该 mtime / sha256 是我**本轮写入前**的核对值；我本轮对它的写入发生在全部被测文件之后（写入后 sha256 = `d3b3f5d87d2e…`），故它作为"他者未触碰本报告"的证据成立 |
| `.opencode/skills/`（60 文件） | — | — | ✅ `09-01` 后被改 **0** |
| `.opencode/agents/**`（12 文件） | **09-15 00:03:23 – 00:04:09** | — | ⚠️ **归属不可由 mtime 判定**：该窗口与本轮回写窗口（00:03:51–00:06:59）**重叠**，且 workpad 的 T07 行戳为 23:31（与 mtime 不符）。**不判为越界** —— 编辑专家文件是本 change 的设计要求（T07），用户声明该轮次已授权；但**"未越界"在此只能依内容与授权记录成立，不能依 mtime 成立** |

**结论：未越界**（本轮改动严格限于 5 份 spec + `design.md` + `execution-contract.md`；`qc-report.md` 未被他人改动；技能库、台账模板、规则/执行/引导文档、配置清单、词汇表、领域模板、ADR、运行时副本均未在本轮被触碰）。**唯一边界提示**：`.opencode/agents/**` 的 mtime 与本轮窗口重叠，归属只能按内容判定。

## §7 G2 新基准哈希（我的独立复算）

按 `design.md` §4.2 算法独立实现（去 BOM → 行尾归一 `LF` → 删行尾空白 → 末尾空行压缩 → `sha256`；聚合 = `sha256(join_{sort_by_path}(path+"\n"+h+"\n"))` 取前 12 位）：

| 计算 | 我的值 | 对主 Agent 自述值的交叉验证 |
|---|---|---|
| **G2 被审产物集（7 文件，仓库根相对路径）** | **`31e4a6291a60`** | ✅ **与自述 `31e4a6291a60` 完全一致**（旧值 `8680f313f2d7` 作废） |
| 当前环境戳 `revision`（`AGENTS.md`+`WORKFLOW.md`+`docs/glossary.md`） | **`8224f6692afa`** | ✅ 与 workpad 现值一致；且与两份运行时副本派生标记一致（⇒ 副本无需重同步） |
| 单文件 `h(f)`（用于聚合） | `AGENTS.md` `a44b5dd9…`、`WORKFLOW.md` `913ac1e6…`、`docs/glossary.md` `029199e9…`、`openspec/config.yaml` `f299b5dc…`、`CONTEXT.md` `a199e647…` | ✅ 与 workpad 记载**逐条一致** |

**可复算性结论**：算法与路径口径（仓库根相对、字典序、`path+"\n"+h(f)+"\n"` 拼接、12 位截断）**第三方可完全复现**——两次独立取值（`revision`、G2 集）均命中，且 7 个成员文件的 `h(f)` 逐条一致。本轮无路径口径歧义。

## §8 本轮发现的问题与修复清单

### 🔴 新引入/新暴露的 blocking（2 项，均为 fatal 判据层面）

**🔴N1（`V3-R3-1` fatal 不通过）—— 规约侧加了义务，实现侧未跟进，且判据依赖不可靠证据**
- **事实**：`progress-observability` R3 在本轮回写中新增"**时间戳的四条填写要求**"（真实写入 / 不得晚于落盘 / 行序单调不减 / 越界给依据）并把 `V3-R3-1` 判据扩为"四条齐备且可机械核对 + **对实例台账做一次核对（末条戳 ≤ 台账 mtime、行序单调不减）**"；**但**：① 台账模板 `.superpowers/sdd/progress.md` 的填写说明**无**该四条（实测 `真实写入`/`不得晚于`/`单调` = 0/0/0）；② 实例台账 `workpad.md` 末条戳 `2026-09-15T00:40` > 台账 mtime `23:56:05`（且晚于实测墙钟 `00:10`）——**未来时间戳**；③ 进度表存在 **3 处行序逆序**（23:13→23:12、23:31→23:29、00:12→23:52）。
- **根因（结构性）**：该义务是**本轮回写新加的**，而承载它的文件（台账模板 / 实例台账）**不在任何未完成 ticket 的归属集合内**（T05 已于 23:28 完成，其 AC 早于该义务）⇒ 与 workpad #114/#128 同源的"**AC 要求的落点在派发时无 ticket 承载**"第二次复发（第一次是 `V5-R1-1`）。
- **判据自身缺陷**：第 ② 条以"台账文件的末次修改时间"为判据，而**本环境 mtime 已被本 change 自己证明不可靠**（workpad Confusion #85；本轮又得一例：`workpad.md` mtime `23:56:05` 与其含 `00:40` 戳的内容不可能同时为真）⇒ 该子判据在**本环境不可靠**。
- **修复（需 Phase 1 决策 + Phase 3 落地，两处均不在 G2 冻结集内）**：
  1. **Phase 1 决策**：把第 ② 条改为**不依赖 mtime** 的可判形式 —— 建议"**该值必须 ≤ 台账的末次写入依据（`workpad.md` 条目文本中给出的写入时刻 / 或该阶段的进度条目时序），并**必须不晚于墙钟**"；同时明确"实例台账若尚未满足，须由**哪张 ticket** 补齐"（契约层补一条承载 ticket 或扩展 T05 的归属）。
  2. **Phase 3 落地**：① 台账模板填写说明补入该四条（形状归模板）；② 修正实例台账的违例时间戳与 3 处逆序（或按新判据给出依据）；③ 复核后再请裁判确认。

**🔴N2（`V4-R2-1` fatal 判据二义 ⇒ 不能判为通过）—— 片段提取规则未定义，两种合法读法结论相反**
- **事实**：判据只写"按'数字 + 个 + 20 字符内出现技能'扫描**片段**并与允许清单比对"，未定义"片段"边界。实测：**读法 A（贪婪/最左最长）** 在 `AGENTS.md` 得 1 处、运行时副本得 2 处清单外片段（如 `24 个技能 = 19 个上游内嵌技能`）；**读法 B（到其后第一个'技能'为止）** 两处均得 **0**。
- **加重因素**：使两读法分歧的语料正是**本轮 T01/T08 引入的嵌套括号写法**（`24 个技能（19 个上游内嵌技能 + 5 个 OpenSpec 自带技能）`）；且该 change 的 workpad 自身对"两读法是否分歧"记载**互相矛盾**（#113 说分歧、#130 说一致），说明这一歧义此前已被观察到但未消解。
- **修复（Phase 1，一行判据）**：在 `doc-config-governance` R2 的判据与 `V4-R2-1` 的"验证方式"列写明片段规则，建议："**片段 = 数字 + `个` + 到其后第一个'技能'为止的连续子串**"；或反向规定"读法 A 下清单外 = 0"，并**同 change 回写**（改判据即改规约集 ⇒ G2 重过）。

### 🟡 Non-blocking（记录，不阻断放行）

- **🟡R-1（上轮遗留，仍在）**：`gate-quality` 第 77 行与 `V2-R4-1` 判据列自称"本（capability）全文以反引号给出标题名的位置共 **3 处**"，实测子串 **4 处**（行首仍为 1，断言本身仍成立）。修法：把"3 处"改为"4 处（含本判据列自身）"或删去具数。**不影响判据语义**。
- **🟡R-3（本轮新增，措辞过期）**：`glossary-and-contract-precedence` 的 Implementation Notes 仍写"…并在 Phase 2 退回后接受**一次**受控澄清"，而实际已有**两次**登记（#1/#2）。无验证行覆盖它，属描述性文字不一致。
- **🟡R-4（本轮新增，advisory 缺口）**：本 change 引入的机制术语「**受控澄清**」已在规约集、词汇表顶部、`V4-R5-1`/`AC7` 中作为规则概念使用，**但词汇表无该条目**（`V5-R2-1` advisory 判据缺口）。受"词汇表只允许受控澄清、不得新增术语"的冻结范围限制，**本轮不可补** ⇒ 建议下一 change 入表并加 `_Avoid_` 反例（与 workpad #121 同源）。**注意**：若下一 change 补入，需按其自身的 G2 处理。
- **🟡R-5（证据边界，已在 §6 标注）**：`.opencode/agents/**` 的 12 个文件 mtime（00:03:23–00:04:09）与本轮回写窗口重叠 ⇒ "T07 授权改动、非越界"这一结论**只能依内容与授权记录成立**，不能依 mtime 成立；建议后续 change 让主 Agent 统一持有只读基线（workpad #111 已建议）。
- **💭R-6**：`workpad.md` 含**未来时间戳**（`00:12`、`00:40`）而墙钟实测 `00:10`，且其 mtime（`23:56:05`）与之不可能同时为真 —— 与 🔴N1 的判据缺陷同源，建议按 N1 的修复一并处置（该台账同时是"实例台账"的示范，其时序可信度直接影响 `V3-R3-1` 的可用性）。

### ✅ 修复后判定条件

**修复清单**：🔴N1（Phase 1 决策 + Phase 3 落地）、🔴N2（Phase 1 判据回写）；建议一并处理 🟡R-1 / 🟡R-3（各一行）、🟡R-4（记入下一 change）。
**放行条件**：上述 2 项 blocking 修复后，由我**仅针对 `V3-R3-1` 与 `V4-R2-1` 两行复跑**（含模板/实例复核与两种读法对照），其余 40 行沿用本轮实测结论（其证据所依赖的文件若被改动，则相应行需一并复跑）。**修复完成后 G2 基准哈希将因规约集再次变化而重新计算**（本轮报出的 `31e4a6291a60` 届时作废）。

---

## G2 复跑（2 行 · 订正后）

**范围**：只复跑上轮不通过的 2 行（`V3-R3-1` / `V4-R2-1`）+ 必要连带核对（矩阵结构、相邻行、归属三处、design 问题 13 例数、哈希、越界）。**其余 40 行沿用上轮实测结论**（其证据文件的 sha256 已逐条核对未变，见 §4）。

### §1 `V3-R3-1`：**已通过**

| 复核项 | 实测证据 | 判定 |
|---|---|---|
| ① 模板四条齐备 + 显式声明不以 mtime 为判据 | `.superpowers/sdd/progress.md` 新增 `### ⑩ 时间戳的填写要求（四条，可机械核对）`：第 1 条"真实写入时刻（不得预填/补填/推断）"、第 2 条"**不得晚于本次落盘时刻，且不得晚于墙钟**…**判据取不晚于墙钟的落盘时刻，不以文件系统 mtime 作为判据**"、第 3 条"行序与时间戳单调不减"、第 4 条"越界须给可复算依据"；关键词机械核对：`真实写入` 1 / `墙钟` 2 / `单调` 1 / `依据` 1 / `不以文件系统 mtime` 1 / `四条` 3 —— 与契约 T05 AC 的核对项逐项对齐 | ✅ |
| ② 实例台账满足四条（**我亲自跑**） | **单调性**：进度表 **21 行逆序对 = 0**（实测序列 `22:48…23:43, 00:12, 00:12, 00:13` 全不减）；门禁记录表 **2 行单调**（`22:48 < 23:14`）。**无未来戳**：全部时间戳 ≤ 当前墙钟（本轮实测 `2026-09-15T00:17`），末条戳 `00:13`。**文本自洽**：行 78/79 文本声明的"先于本窗口（≥23:50:30）"与其 `00:12` 戳相容；行 80 文本声明的越界窗口亦与 `00:13` 相容。**订正披露**：`### 时间戳订正记录（主 Agent · 按 V3-R3-1 的违例订正条款）` 逐条列出 **4 行**（行 64 `23:12`→`23:13`；行 73 `23:29`→`23:31`；行 79 `23:52`→`00:12`；行 80 `00:40`→`00:13`）**原值 + 违例形态 + 理由**，并另披露环境戳 ④ 的畸形值订正（`00:0x` → `2026-09-15T00:01`，行 93）—— **未做静默重写** | ✅ |
| ③ 承载义务的 ticket 归属已明确 | 契约**三处**齐备：§0 归属表 T05 行（`:36`）"**归属补充（G2 重过 🔴N1）**：台账模板的时间戳四条填写要求属本 ticket（由承接轮落地）"；T05 notes（`:207`）展开归属理由与承接轮定义、并明确"实例台账既有违例归其唯一写者（主 Agent）订正后交复核"；T05 AC（`:213`）给出机械核对方式（关键词命中 + 条款计数四条） | ✅ |
| 规约侧不依赖 mtime | `progress-observability` R3 第 2 条已改为"不得晚于本次落盘时刻，且不得晚于墙钟（判据取不晚于墙钟的落盘时刻）…须与条目文本时序声明自洽"，并新增独立段「**判据不得依赖文件系统 `mtime`**」（附本环境两例实证 + 明确"mtime 可作线索、不得作判据"）；`V3-R3-1` 判据列与 DoD 同步改为不依赖 mtime，且明确"对模板生效前已存在的违例，由台账唯一写者订正后复核" | ✅ |

### §2 `V4-R2-1`：**已通过**

| 复核项 | 实测证据 | 判定 |
|---|---|---|
| 片段规则成为唯一定义 | `doc-config-governance` R2 写入"**片段提取规则（唯一定义，不得另采读法）**：片段 = 一个数字 + `个` + 到其后**第一个「技能」**为止的连续子串…**不得贪婪延伸、不得跨片段合并**"，并**明文禁用贪婪读法**（"属判据二义，不得使用"）；`V4-R2-1` 判据列同步 | ✅ |
| 四处位置实跑（按新规则） | `AGENTS.md` 7 片段 / `WORKFLOW.md` 0 / `README.md` 0 / 运行时副本 3 → **清单外合计 = 0** | ✅ |
| 嵌套写法切分 | `24 个技能（19 个上游内嵌技能 + 5 个 OpenSpec 自带技能）` → 切分为 **3 个片段**（`24 个技能` / `19 个上游内嵌技能` / `5 个 OpenSpec 自带技能`），**全部在允许清单内** | ✅ |
| 四种漂移形态全部可捕获 | 注入检验：`19 个内嵌技能` / `19 个流水线技能` / `19 个方法论技能` / 字面 `19 个技能` → **每种恰好 1 处清单外**（4/4 命中） | ✅ |
| 两读法分歧是否消除 | 贪婪读法在现状语料上仍得 3 处清单外，但**判据已明文禁用该读法** ⇒ 分歧不再是"两种合法读法"，二义性消除：判据现在**只有一个合法读法且可机械执行** | ✅ |

### §3 非阻断项（3 项，均**不要求**在本 change 内改动）

- **🟡T-1（模板一处过期注）**：`.superpowers/sdd/progress.md:88` 的「**【张力，待另一轮改为不依赖 mtime 的形式】**…该等价关系的替换由另一轮…收口」是在规约侧收口**之前**写入的（模板 00:14:15 < 规约 00:16:23），现已成为**过期文本**（规约 R3 已明写"本条同时收口承诺中的张力"）。**⑩ 的四条与"不以 mtime 为判据"声明本身不受影响**。修法：删去该段或改为"已由本轮收口"。**注意：模板不在 G2 被审产物集内 ⇒ 改它不会改变 `ffebb932594a`、无需重过 G2**。
- **🟡T-2（判据一处措辞范围）**：R3 第 3 条写"**同一台账内**行序与时间戳单调不减（**按文件行序**自上而下）"。实测两种读法：**表内**读法 → 进度表 21 行 + 门禁表 2 行**均单调** ✅；**全文件**读法 → 门禁记录表末条 `23:14` 后接进度表首条 `22:48`，命中 1 处回退 ❌。**裁定：按表内读法判通过**，理由：① 模板 ⑩ 第 3 条的落地表述是"**新增行**的时间戳不得小于**前一行**"（追加语义 = 各表独立增长）；② 全文件读法在本模板的固定版式下**结构性不可满足**（门禁记录表恒在进度表之上，而门禁发生时刻必然晚于最早的进度行）⇒ 属**判据措辞缺陷**而非台账缺陷。建议下一 change 把措辞改为"**每张表内**行序单调不减"（**本轮不要改**：改规约集 ⇒ 作废哈希并触发 drift）。
- **🟡T-3（订正值的取值形式）**：订正记录中行 73 的理由写"取前一行值使单调不减成立"—— 该订正值系**为满足第 3 条而与前行相等**，与第 1 条"必须是真实写入时刻（不得从别处推断）"存在张力。**裁定：可接受**（已逐条披露原值与理由、非静默重写；在分钟粒度 + 并行派发下真实次序不可复原，且这是第 3 条唯一可行的补救形式）。建议下一 change 在 R3 或模板 ⑩ 中明确"**模板生效前既有违例**的订正形式"（例：订正为不早于前一行、不晚于后一行的区间值并披露），使第 1 条与第 3 条不打架。

### §4 连带回归（实测数字）

| 项 | 期望 | 实测 | 判定 |
|---|---|---|---|
| 矩阵行数 | 13/11/11/11/10 = 56 | **13/11/11/11/10 = 56** | ✅ 未受影响 |
| 列数 | 6 | **6/6/6/6/6** | ✅ |
| 行首锚定 | 各 1 | **1/1 × 5** | ✅ |
| R↔V 差集（正/反向） | 5/5 空 | **5/5 空、反向 5/5 空** | ✅ |
| ID 重复 | 0 | **0** | ✅ |
| DoD 三条固定项 | 5/5 | **3/3 × 5** | ✅ |
| 相邻行未被连带改动（抽查） | 原文一致 | `V3-R2-2`/`V3-R3-2`/`V3-R4-1`/`V4-R1-1`/`V4-R3-2` 判据文本与上轮记录一致 | ✅ |
| `design.md` 问题 13 对照表例数 | 5 | **5**（含新增第 5 例 + 「**回写规约即视为新增义务 ⇒ 必须重跑归属检查**」衍生校验） | ✅ |
| 🟡R-1（上轮遗留） | 已改 | `gate-quality` 第 77 行与 `V2-R4-1` 判据列均改为"共 **4 处**（含本说明段与判据列自身，行首标题仅 1 处）" ⇒ 与实测 4 处一致 | ✅ 已修复 |
| 🟡R-3（上轮遗留） | 已改 | `glossary-and-contract-precedence` Implementation Notes 改为"…接受受控澄清（**本 change 共两次**：登记 #1…；登记 #2…；**次数不设上限**，每次须授权 + 登记）" | ✅ 已修复 |
| 🟡R-4（「受控澄清」未入表） | 本轮不处理（按裁定） | 未处理 | 已记录（下一 change） |

### §5 G2 新基准哈希（我的独立复算）

| 计算 | 我的值 | 交叉验证 |
|---|---|---|
| **G2 被审产物集（7 文件）** | **`ffebb932594a`** | ✅ **与主 Agent 自述一致**；上轮 `31e4a6291a60` 作废 |
| 当前 `revision`（关键文档集） | **`8224f6692afa`**（未变） | ✅ 与 workpad 环境戳、两份副本派生标记三者一致 ⇒ 依 R6 推论**副本无需重同步** |
| 单文件 `h(f)` | 仅 `state-machine-semantics/spec.md` 保持 `4253d2ac…`；其余 6 个成员均变化（`design.md` `4b877f46…`、契约 `aa71d006…`、doc-config `ff58b40c…`、gate-quality `f0b3427d…`、glossary `4f1ed3e8…`、progress `408e005d…`） | ✅ 与"本轮只改 4 份 spec + design + 契约"一致 |

### §6 越界检查（sha256 + mtime）

| 对象 | mtime | sha256（前 12） | 裁定 |
|---|---|---|---|
| 本轮应改：`specs/doc-config-governance`(00:14:37)、`design.md`(00:15:26)、`specs/gate-quality`(00:15:36)、`specs/glossary-and-contract-precedence`(00:15:40)、`specs/progress-observability`(00:16:23)、`execution-contract.md`(00:16:39)、`workpad.md`(00:17:18)、`.superpowers/sdd/progress.md`(00:14:15) | 00:14:15–00:17:18 | — | ✅ 与声明集合**完全一致**（`state-machine-semantics/spec.md` mtime = 00:03:51，属上一轮，**本轮未动**） |
| `AGENTS.md` / `WORKFLOW.md` / `README.md` / `openspec/config.yaml` / `docs/glossary.md` | 23:41:34 / 23:41:43 / 23:18:40 / 23:27:56 / 23:51:13 | `a44b5dd9980b` / `913ac1e6d6a4` / `a2af6f5e2a5e` / `f299b5dc834f` / `029199e9f575` | ✅ **未动**（哈希与上轮记录逐条相同） |
| `.superpowers/progress.md` / `task-brief-template.md` / `CONTEXT.md` | 23:28:18 / 23:28:30 / 08-22 | `fb22b41386b4` / `f0653623833e` / `a199e64712bd` | ✅ **未动** |
| 两份运行时副本 | 23:51:37 / 23:51:40 | `7014971555b2`（两份相同，`diff` 空） | ✅ **未动** |
| `.opencode/agents/**`（12） | 00:03:23–00:04:09（上一轮） | — | ✅ **本轮未动**（窗口不重叠） |
| `.opencode/skills/`（60） | — | — | ✅ `09-01` 后被改 **0** |
| `qc-report.md` | 00:13:11（我上轮写入） | 写入前 `9ac2b583aa75` | ✅ 未被他人改动（本轮我的两次写入均为本报告自身） |

**结论：未越界**（本轮改动严格等于声明的 8 个文件）。

### §7 复跑结论

- `V3-R3-1` = **已通过**；`V4-R2-1` = **已通过**；其余 40 行沿用上轮结论且证据文件未被改动（§6 sha256 逐条核对）。
- **无新引入 blocking**；3 项非阻断项（🟡T-1 模板过期注 / 🟡T-2 判据措辞范围 / 🟡T-3 订正取值形式）**均不构成本轮放行障碍**，且 **🟡T-2/T-3 明确不在本 change 内改动**（避免作废 `ffebb932594a` 并触发 drift），列入下一 change 的规约改进项。
- **G2 最终结论：`pass`**；基准哈希 = **`ffebb932594a`**（由主 Agent 写入台账门禁记录行）。

---

## 裁判声明（G2 重过 + 复跑）

- 本轮**只写本报告**，未修改任何 spec / contract / design / tasks / proposal / 实现文件（自检：本轮我对 `qc-report.md` 的写入时刻晚于全部被测文件，且 §6 逐条核对了它们的 sha256 未变）。
- 逐行实跑的判定均为**我本人执行**：命令与输出见本报告 §2 的证据列；**未采用** `integration-acceptance.md` 的任何结论（该文件仅作为"被复核对象"存在）。
- 结论与返工模式字段（`微调回流`）依 `design.md` §3.4 出具；主 Agent 有确认或改判权，用户可推翻。
