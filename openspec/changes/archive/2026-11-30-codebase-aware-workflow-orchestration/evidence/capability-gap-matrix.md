# 统一差距矩阵（Task 1 产出）

> 口径：`工程能力 → 原始要求 → 当前实现 → 主流程入口 → 已有证据 → 缺陷/缺口 → 改造方案`
> 证据基线：`evidence/audit-baseline.md`（HEAD `cc1d9ce`）。
> 判定只用三态：已实现（真接线）/ 仅提示词或测试用 / 缺失。**“有文档”不算“已实现”。**

## 1. 能力矩阵

| # | 工程能力 | 原始要求（指令） | 当前实现（文件/证据） | 主流程入口 | 已有证据 | 缺陷/缺口 | 改造方案 |
|---|---------|----------------|---------------------|-----------|---------|-----------|---------|
| C1 | 项目自动探索 | §6.1 安装/初始化/首次启动自动探索，形成项目级+模块级认知 | 未发现画像产物或探索器；`scripts/targetctl.py` 只做目标仓安装/检查/升级 | 无 | 无 | **缺失**。“目录名判架构”无任何约束 | 新增 project-profile 探索器（构建/依赖/模块/调用链/测试资产），产物落 change/target 元数据并带证据 |
| C2 | CodeGraph 自动生命周期 | §6.2 自动探测/加载/初始化/新鲜度/查询/增量/隔离/缓存/恢复/降级；正常启动不需 `--codegraph` | `scripts/ensure-codegraph.sh`（仅钉版本安装/检查）；`wf/context.codegraph_impact()` 要求**已 init**否则 NE；`workflow_ctl --codegraph` 为**可选开关** | `workflow_ctl run --codegraph`；`flow_gate start` **不触碰** CodeGraph | `scripts/java-codegraph-evidence.sh`（测试用） | **缺失**自动 init、新鲜度、worktree 隔离、故障恢复；默认不参与 | 新增 codegraph lifecycle 模块：ensure→status→init/sync→freshness→degrade；接入 `flow_gate start`；无索引时**显式 blocked/降级**，禁止静默跳过 |
| C3 | 项目知识服务需求阶段 | §6.3 需求专家访谈前获取已有业务/相似功能/实体/上下游/权限/接口/历史/测试 | 上下文装配只覆盖 rules/role/task/artifacts/handoff/design/specs/evidence；**无项目画像层** | 无 Phase 0 上下文装配入口 | `wf/context_governance.py` 测试 | **缺失**。CodeGraph 查询即使发生也未进入需求结论 | 给 Phase 0 增加 project-knowledge 装配层；需求产物必须引用查询证据哈希 |
| C4 | 意图识别（表达 vs 真实需求） | §7.1 区分目标/方案/约束/事实/推断/假设/待决 | `clarify.md §0″ 意图卡`（advisory 形状）；`eval/intent` runner | `runtime-skills/sdd` 提示词 | `verify.py intake`（advisory） | **部分**：主流程不强制，靠 Agent 自觉 | 意图卡字段结构化并纳入 G0；A/B 类问题先自查 |
| C5 | 隐含需求与跨能力发现 | §7.2/7.3 动态检查 21 维；跨业务影响 | `cross-capability-probe` 技能；clarify 十维覆盖网格；`verify.py delivery-chain` | `runtime-skills/sdd` | `delivery-chain` 形状核对 | **部分**：无项目证据驱动的自动触发；不阻断 | 维度选择规则化（类型/变更面/风险驱动）；跨能力表纳入 G0 fatal |
| C6 | 多轮需求访谈状态机 | §8.1 可执行/可暂停/可恢复；至少 12 状态 | 全仓 `interview` **0 命中** | 无 | 无 | **缺失** | 新增 interview 状态机（复用 decision store + session resume 语义），状态可序列化、可恢复、与需求版本绑定 |
| C7 | 问题分类 A/B/C/D | §8.2 A 证据可解 / B 专家自主 / C 用户澄清 / D 人工决策 | 无机器表示；仅访谈口径提示词 | 无 | 无 | **缺失** | 引入 question ledger：每问带 class/source/evidence/answer/status；A 类不得直接问用户 |
| C8 | 访谈结束条件（DoR） | §8.4 目标/边界/规则/阻塞项/冲突/AC/高风险假设/对抗/用户确认 | G0 只在 `done/archived` 用 baseline 哈希；**Phase 1 入口不检查** | `flow_gate phase` | 实证：空 change 进 Phase 1 PASS | **缺失**（核心绕过） | 新增 requirement-readiness 判据；Phase 1 入口强制 G0 pass+verified；缺项 ⇒ return/blocked |
| C9 | 需求来源与假设治理 | §9 来源类型、requirement/assumption ledger、版本+哈希 | `clarify.md`/`assumptions.md` 模板；`verify.py assumptions`（advisory） | 文档约定 | advisory 检查 | **部分**：无结构化 ledger；无“推断冒充确认”机械拦截 | 新增 requirement-ledger.json（来源枚举+证据+版本+哈希）；来源=agent 的条目不得计作用户确认 |
| C10 | 独立需求对抗 | §10 独立专家评审；阻塞项回流 | `acceptance-attack-list.md` 模板；Maker≠Checker 原则 | 提示词 | 无独立执行证据 | **部分**：无独立 subagent 派发记录，无流程效果 | 对抗产出结构化 findings（阻塞/澄清/可探索/建议/延后）；阻塞项使 G0 不成立 |
| C11 | 共同理解与真实确认 | §11 13 项摘要 + 宿主交互 + 确认/修改/删除/补充/调研/重谈/暂停 | `human-brief.md` 模板；decision broker/gate | 无需求基线确认类型 | 决策体系有 hash 绑定能力 | **缺失**：无“需求基线 + 用户确认 + 哈希/版本”绑定 | 新增 baseline 对象；确认走 Decision Gate（L3、hash-bound）；产物改动 ⇒ 确认失效 |
| C12 | G0 DoR 强化与不可绕过 | §12 14 项检查；区分机械/语义；禁止绕过 | 只有风险档位 + 规则包 +（可选）决策；G0 仅在收尾复算 | `flow_gate start/phase` | 实证绕过 | **缺失** | 实现 DoR 机械子集 + 语义评审分离；CLI/恢复/Worker 三入口统一校验 |
| C13 | 需求变更重新对齐 | §13 变更影响分析 + 失效范围 | `reconcile` 只覆盖门禁 baseline 哈希；无需求版本链 | `flow_gate done` | 无 | **缺失** | 需求基线版本化；变更 ⇒ 受影响确认/设计/任务/测试/门禁证据失效并记录 |
| C14 | 全宿主人工交互 | §14 ZCode/Cursor/Claude/Codex/Cline/Roo/Windsurf/Copilot/Gemini/OpenCode/通用 | 适配器 6 个 + P1 structured-chat 5 个；probe H0–H3；ZCode 有真实 UI 证据 | `decision_ctl` / `flow_gate` | `unified-human-decision-orchestration/evidence/zcode-real-ui` | **部分**：除 ZCode 外无真实宿主证据；禁止伪造 | 逐宿主实测并记录 H 等级；缺环境 ⇒ NOT_EVALUATED；不得由 agent-mediated 承担 L3 |
| C15 | 上下文分层继承 | §15 项目/Change/任务/私有四层；四策略 | `wf/context_governance.py` 四策略 + 权限/污染/预算/provenance | `workflow_ctl` Phase 3 | `test_context_governance` | **部分**：缺项目级/Change 级知识层；Phase 0/1 未接入 | 增加 project/change knowledge 层；需求基线作为 change 级必传产物 |
| C16 | 复用优先闭环 | §16 REUSE→EXTEND→REFACTOR→NEW；生成后验证真实复用 | `selection-matrix.md`；`architecture-fitness`；规则文本 | Phase 1/3 | 部分 change 样例 | **部分**：无“候选代码 vs 复用方案”的生成后核对判据 | 新增 reuse-plan 结构 + 生成后候选核对（CodeGraph 调用关系）；误复用失败样本 |
| C17 | 六阶段接线 | §17 每阶段证明真实接线 | `flow_gate`（start/phase/dispatch/task-done/merge/done）+ `workflow_ctl` | 主链路 | `verify.py commands/dispatch` | **部分**：Phase 0→1 缺需求门禁；Phase 0 无状态机入口 | 在既有 flow_gate 上加 requirement gate；不新造平行工作流 |
| C18 | 效率/并发/恢复治理 | §18 复用基线/缓存/去重/风险驱动深度/预算/隔离/重试/恢复 | `SessionStore`、`LeaseStore`、context 预算、recovery | Phase 3 | 相关测试 | **部分**：访谈无恢复；无项目画像缓存 | 访谈状态持久化 + 已答问题复用；缓存键含索引版本 |

## 2. 审计十问（逐条裁决）

| # | 问题 | 裁决 | 证据 |
|---|------|------|------|
| 1 | SDD 能否无合法需求共识直接路由 Phase 1？ | **能（已实证）** | 空 change：`flow_gate start` exit 0 → `phase --phase 1` exit 0 |
| 2 | G0 能否识别伪造的用户确认？ | **部分** | 决策体系校验 hash/trust/identity；但需求基线**没有**绑用户确认，伪造“确认文档”无判据 |
| 3 | 需求访谈是否可恢复？ | **否** | 全仓无 interview 状态/存储 |
| 4 | CodeGraph 是否默认参与需求分析？ | **否** | `--codegraph` 可选；Phase 0 无上下文装配 |
| 5 | 需求专家是否收到已有业务能力/项目知识？ | **否** | 无 project profile/business capability map 层 |
| 6 | 需求对抗是否真正执行并影响流程？ | **否（仅文档）** | 无独立执行证据；阻塞项不改变 G0 |
| 7 | 宿主原生提问是否真正接入？ | **部分** | decision_ctl 有适配器与 H 探测；Phase 0 访谈未接 |
| 8 | 用户不答核心问题时流程能否继续？ | **能（绕过）** | 决策按 phase 过滤；pending phase0 决策不阻塞 phase1 |
| 9 | 需求变更后旧设计/门禁/确认是否被错误复用？ | **是** | 无需求版本链；仅产物哈希 drift（且当前已有一例） |
| 10 | 是否存在直接执行 Worker 绕过需求对齐？ | **是** | `workflow_ctl run --phase 3` 只查 phase 0 start 与 phase 3 门禁，不查 G0 内容 |

## 3. RA01–RA15 初判（审计阶段，非最终验收）

| 编号 | 结论 | 依据 |
|------|------|------|
| RA01 SDD 正常入口及需求访谈 | FAIL | 无访谈状态机；空 change 可进 Phase 1 |
| RA02 基于项目知识的需求分析 | FAIL | 无项目画像层；CodeGraph 非默认 |
| RA03 真实意图识别 | PARTIAL→未验收 | 有意图卡/advisory 判据，未接 G0 |
| RA04 隐含需求及跨业务联动 | PARTIAL→未验收 | 有技能与形状核对，缺自动触发与阻断 |
| RA05 问题分类及访谈效率 | FAIL | 无 A/B/C/D 机器表示 |
| RA06 多轮访谈状态机 | FAIL | `interview` 0 命中 |
| RA07 需求来源及假设治理 | FAIL | 无结构化 ledger/版本/哈希 |
| RA08 独立需求对抗 | FAIL | 无独立执行记录，阻塞项不影响流程 |
| RA09 真实用户交互 | NOT_EVALUATED | 仅 ZCode 环境可用；其余宿主未安装 |
| RA10 需求共同理解确认 | FAIL | 无基线对象与确认绑定 |
| RA11 G0 需求就绪门禁 | FAIL | Phase 1 入口不检查 G0 |
| RA12 需求变更重新对齐 | FAIL | 无需求版本失效链 |
| RA13 专家需求上下文继承 | PARTIAL | 有四策略，但缺项目/Change 知识层 |
| RA14 防止绕过及虚假审批 | FAIL | 直接 Worker / 空 change 进 Phase 1 均可 |
| RA15 需求到代码真实闭环 | NOT_EVALUATED | 未执行存量 Java 项目 E2E |

## 4. CB01–CB15 / 原始冻结指令

**状态：已齐备（CodeGraph 指令全文 + CB01–CB15 条款已落盘）**

已取得三份材料：

1. 综合指令（RA01–RA15 + 20 任务 + 12 场景）。
2. `zcode-openspec-cline-handoff.zip`：A01–A12 与 D01–D12；A05/D05 是 CodeGraph 真实查询要求。
3. 《项目认知、CodeGraph 自动加载与代码复用优先》全文：14 任务 + CB01–CB15 条款（`evidence/source/codegraph-directive.md`，SHA256 fd670581…）。

CB 逐条现状见 `evidence/cb-acceptance-map.md`：15 PASS / 0 PARTIAL（v3 独立验收 PASS）。

## 5. 改造方案总序（建议，不替代 Phase 1 设计）

P0（先堵绕过，否则后续都不可信）：

1. 需求基线对象 + 版本/哈希 + 真实确认（绑定 Decision Gate，L3）。
2. G0 DoR 判据（机械子集）+ 在 `flow_gate phase` 的 Phase 1 入口强制。
3. 决策按依赖而非阶段过滤：phase0 的 pending 阻塞所有依赖任务（含 Phase 3 Worker）。
4. 需求访谈状态机（持久化、可恢复、问题去重、A/B/C/D 分类）。
5. CodeGraph 生命周期（默认参与 + 显式降级），先服务 Phase 0 项目知识。

P1：

6. 项目画像/业务能力图/代码资产图（可复跑命令 + 证据哈希）。
7. 独立需求对抗的结构化 findings 与回流。
8. 需求变更影响分析（失效链）。
9. 复用方案生成后核对。
10. 多宿主实测矩阵（缺环境标 NOT_EVALUATED）。

P2：

11. A/B 对照（同项目/同需求/同模型/同预算）+ 评分口径冻结。
12. 存量 Java 项目完整 E2E 与独立上下文验收。

## 6. 本次实测新增的三处具体缺陷（必须进 Phase 1 设计）

| ID | 缺陷 | 证据 | 影响 | 建议 |
|----|------|------|------|------|
| F1 | pending 的 phase-0 决策不阻塞 phase-1 | `evidence/audit-baseline.md` §7：phase-1 PASS，phase-0 FAIL | “用户未答核心问题仍可继续” | 决策按**依赖闭包**而非 `phase ==` 过滤；未决决策阻塞所有下游阶段/任务 |
| F2 | 提交 phase-0 决策后 `start`/`phase 0` 判 FAIL 而非 `blocked` | 同上：`✗ 人工决策门禁: 待：dec-…`，exit=1；start 因此不写 route.json | Phase 0 入口死锁；无法在“等待用户”状态下继续非依赖工作 | start 不要求 phase-0 决策已批准；等待态返回 `blocked` + 三段式 brief（exit 2），不是 FAIL |
| F3 | `.openspec.yaml` 的 status 枚举无 `blocked` | presence 只接受 aligned/designed/approved/in-progress/reviewed/archived | `blocked` 是 ADR-0002 一等状态，但 change 元数据无法表达 | 增加 `blocked`（或明确 workpad 为唯一状态源、presence 对 blocked 有确定规则） |

这三项都属于“程序化门禁用错了出口”：**等待人 ≠ 失败**；**未决 ≠ 可继续**。

## 7. 脚手架与阶段形状的结构性矛盾（F4）

`new_change.py` 在 status=aligned 时就生成 `design.md` 与 `specs/**/spec.md` 模板，
于是 Phase 0 未通过的 change 立刻被 Phase 1/2 形状判据检查：

- `reports`：有 design.md 但没有 QC/审查报告 ⇒ FAIL；
- `specs`：spec 模板缺 Validation Matrix / Definition of Done ⇒ FAIL；
- `architecture` / `constituent-depth` / `business-landing`：design/深度表为空 ⇒ FAIL；
- `completion`：tasks.md 未生成 ⇒ 判 drift（即使尚未到 Phase 1）。

同时 `completion` 又无条件要求 `specs/**/spec.md` 与 `tasks.md` 存在。
⇒ “Phase 0 未对齐不得设计”与“脚手架强制设计产物存在”互相冲突。

建议：脚手架只产 Phase 0 文件；Phase 1 入口再生成 design/specs/tasks；
`completion` 对 status=aligned 不要求 specs；`reports` 以“Phase 2 已进入”为前提。

## 8. F5：Phase 1 入口不读取 G0 结论（真实 change 复现）

真实 change 的 workpad 中 G0 = `blocked`（CB 原文缺失），但：

```text
flow_gate.py start   --phase 0 → PASS
flow_gate.py phase   --phase 0 → PASS
flow_gate.py phase   --phase 1 → PASS
```

`cmd_phase()` 只做 route + rules +（phase 3 时）task-graph + decision gate，
**没有**读取 workpad 的 G0 行/结论/基准哈希。修复点：phase >= 1 的入口必须
`baseline_evaluate(["G0"])` 且要求结论 `pass` + `verified=true`，否则 `blocked`/`return`。

至此 P0 的四条绕过链已全部有实证：空 change 进 Phase 1、pending phase0 不阻塞 phase1、
G0 blocked 不阻塞 phase1、直接 Worker 不查 G0。
