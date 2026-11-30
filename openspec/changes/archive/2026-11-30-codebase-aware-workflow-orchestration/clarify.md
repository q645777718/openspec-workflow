# Clarify: codebase-aware-workflow-orchestration

**Change**: `codebase-aware-workflow-orchestration`
**Owner**: `product-manager`
**状态**: `aligned`（源材料齐备；G0 待复核）

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | integration, async, auth, data, UI |
| 风险等级 | high |
| 未知度 | high |
| 必答维度 | 1,2,4,5,6,7,8,9,10 |
| 可 N/A 维度及理由 | 无（3 交互与 UX 为条件必答：宿主交互属外部能力，本 change 只定义协议与证据，不实现宿主 UI） |
| 本轮问题预算 | 15 |
| 停止条件 | 阻塞性决策关闭、CB 原文补齐、真实用户确认需求基线；否则停在 blocked |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 在既有六阶段流水线上工作的主 Agent 与全部专家；目标项目是存量业务工程 | 用户 |
| 成功标准（可度量） | 无项目认知不进设计；无需求共识不进架构；无用户确认不执行依赖该决策的任务；关键结论可追溯到源码/证据 | 用户 |
| 非目标 | 重定义六阶段；并行派发默认化；伪造宿主/模型/E2E 证据 | 用户 |
| 硬约束 | 复用既有 flow_gate/decision/context/workpad，不新建平行工作流；原冻结门禁继续有效 | 用户 |

## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 让流水线真正“理解项目、理解需求、复用优先、重大决策由人确认” | 用户确认 | shared-understanding.md v1（用户确认 2026-11-30） |
| INT-2 当前痛点 | 项目认知缺失、CodeGraph 需显式开启、需求访谈靠提示词、G0 可被绕过 | 仓库事实 | evidence/audit-baseline.md §3；evidence/capability-gap-matrix.md |
| INT-3 约束 | 不推倒重来；不破坏六阶段与冻结门禁；不伪造证据；不与单一宿主耦合 | 用户确认 | Q1/Q5 决策；AGENTS.md 四条铁律 |
| INT-4 非目标 | 新增更多 Agent/Skill/Markdown 冒充工程能力；以固定问题数冒充需求质量 | 未知 | proposal.md；clarify §6 DoR |
| INT-5 已确认事实 | G0 不在 Phase 1 入口生效；无访谈状态机；CodeGraph 可选 | 仓库事实 | `python3 scripts/verify.py all`；`flow_gate.py phase --phase 1` 实证 |
| INT-6 未决决策 | N/A（Q1–Q6 已全部关闭） | N/A | open-questions.md；dec-c26c/1c23/b489/344c/9f8c/f3bf |
| 用户 / 角色 | 主 Agent（唯一对外）、17 专家、人类审阅者/审批者 | 仓库事实 | AGENTS.md 专家清单 |
| 核心流程与范围 | 初始化项目认知 → Phase 0 需求对齐 → G0 → Phase 1 设计/复用 → Phase 2 QC → Phase 3 实现/测试 → Phase 4 审查 → Phase 5 归档 | 用户确认 | Q1 决策（冻结六阶段）；proposal.md；REQ-17 |
| 明确约束 | 一次一问；A 类问题先查证据；L3 决策必须真实人工；变更后旧确认失效 | 仓库事实 | AGENTS.md Phase 0/决策层 |
| Agent 推断（待验证） | 把需求基线做成 decision 绑定的哈希对象可复用现有 Decision Gate | Agent 推断 | assumptions.md A5 |
| 待确认假设 | 见 assumptions.md A1–A12 | 假设 | assumptions.md |
| 未决决策 | N/A（Q1–Q6 已全部关闭） | N/A | open-questions.md |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 接口 是（`scripts/flow_gate.py` 入口与 `scripts/wf/context.py` 协议）；数据 是（新增需求基线/ledger 结构）；安全 是（`scripts/wf/decision/gate.py` 信任与哈希校验）；权限 是（L3 决策）；性能 是（`templates/context-governance.json` 预算）；并发·分布式 是（DAG lease/session resume）；故障恢复 是（resume/访谈恢复） | risk-profile | risk-profile.md §2；`python3 scripts/verify.py decision` |
| 验收条件 | RA01–RA15 与 CB01–CB15 逐条 PASS/FAIL/NOT_EVALUATED（CB 条款已取得） | 用户确认 | shared-understanding.md 第 11 项；requirement-trace.md |
| 测试维度 | normal / exception / boundary / extreme / distributed | Agent 推断 | test-strategy.md；distributed 见 REQ-6/REQ-14 |
| 风险档位与证据 | high；authz/security/cross-module/user-facing 命中 | risk-profile | risk-profile.md |

**提问记录（只列会改变结果的）**

| Q-id | 问题（一次一个） | 会改变什么 | 不同答案的后果 | 状态 |
|------|------------------|-----------|----------------|------|
| Q1 | 指令 §十七 的 Phase 2/4 职责与冻结六阶段冲突，以谁为准？ | 阶段接线与门禁位置 | 以指令为准⇒重定义六阶段；以冻结契约为准⇒活动映射到现有阶段 | 已答：冻结六阶段 |
| Q2 | CodeGraph 是否允许在目标仓自动 init（写索引）？ | 自动生命周期与副作用授权 | 允许⇒可默认参与；不允许⇒保持 blocked 并记录降级 | 已答：授权+consent |
| Q3 | CB01–CB15 与原始 CodeGraph 指令原文在哪？ | 范围闭包是否成立 | 缺失⇒闭包不成立、验收不完整 | 已答：全文已提供并落盘 |
| Q4 | 本次可用于真实交互验收的宿主有哪些？ | RA09/场景十证据 | 仅有 ZCode⇒其余 NOT_EVALUATED | 已答：仅 ZCode |
| Q5 | 新 G0 强制是否追溯适用于存量活动 change？ | 存量 change 状态与 drift 判定 | 追溯⇒存量 change 可能被判 drift | 已答：不追溯 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 主 Agent、product-manager、architect、QC、实现/测试专家、评审、技术写作 |
| 任务/旅程 | 初始化认知 → 需求访谈/对抗/确认 → 设计与复用 → 实现 → 测试/审查 → 归档 |
| 数据与实体 | 项目画像、需求基线、question/assumption/decision ledger、门禁记录、证据 |
| 接口/集成 | flow_gate、verify.py、decision_ctl、context assembler、CodeGraph CLI/MCP、宿主适配器 |
| 质量属性 | 不可绕过、可追溯、可恢复、预算受控、上下文隔离 |
| 约束 | 不改上游技能正文；workpad 单状态源；证据可复跑 |
| 未知 | CB 原文、宿主可用性、阶段映射裁决 |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-1 | 自动探索目标项目并形成项目级/模块级画像（指令 §6.1） | 用户 | P0 | 画像产物 + 可复跑命令输出 | open |
| REQ-2 | CodeGraph 自动探测/加载/初始化/新鲜度/隔离/恢复/降级（§6.2） | 用户 | P0 | 无 `--codegraph` 也参与；失败有明确降级/blocked | open |
| REQ-3 | 项目知识进入需求专家执行上下文（§6.3） | 用户 | P0 | 需求产物引用查询证据哈希 | open |
| REQ-4 | 区分用户表达与真实需求（§7.1） | 用户 | P0 | 意图卡来源分离 + 负样本 | open |
| REQ-5 | 主动发现隐含需求与跨业务联动（§7.2/7.3） | 用户 | P0 | 维度按类型/风险动态选择；跨能力表 | open |
| REQ-6 | 多轮需求访谈状态机（§8.1/8.3） | 用户 | P0 | 状态可序列化；重启恢复 | open |
| REQ-7 | 问题分类 A/B/C/D 后再决定是否问用户（§8.2） | 用户 | P0 | A 类不得直接问用户；D 类进决策门禁 | open |
| REQ-8 | 访谈结束条件（DoR）而非固定轮数（§8.4） | 用户 | P0 | DoR 清单逐项证据 | open |
| REQ-9 | 需求来源与假设台账（§9） | 用户 | P0 | 结构化 ledger；推断不得记为用户确认 | open |
| REQ-10 | 独立需求对抗并处理阻塞项（§10） | 用户 | P0 | 独立执行记录；阻塞项使 G0 不成立 | open |
| REQ-11 | 共同理解摘要 + 真实用户确认（§11） | 用户 | P0 | L3 hash-bound 确认；版本匹配 | open |
| REQ-12 | G0 DoR 强化且不可绕过（§12） | 用户 | P0 | 四入口负样本均被拒 | open |
| REQ-13 | 需求变更影响分析与失效链（§13） | 用户 | P0 | 受影响项清单 + 旧确认失效 | open |
| REQ-14 | 全宿主统一人工交互（§14） | 用户 | P0 | 实测矩阵；缺环境 NOT_EVALUATED | open |
| REQ-15 | 项目/Change/任务/私有四层上下文继承（§15） | 用户 | P0 | provenance + 隔离测试 | open |
| REQ-16 | 复用优先 + 生成后核对（§16） | 用户 | P0 | 候选代码与复用方案一致 | open |
| REQ-17 | 六阶段真实主流程接线（§17） | 用户 | P0 | 每阶段有程序化入口与证据 | open |
| REQ-18 | 效率/缓存/预算/并发/重试/恢复治理（§18） | 用户 | P1 | 简单需求不膨胀；复跑耗时与 token 记录 | open |
| REQ-19 | 12 个新增验收场景可执行（§19） | 用户 | P0 | 场景逐条 PASS/FAIL/NE | open |
| REQ-20 | A/B 对照与独立上下文验收（§21/§24） | 用户 | P1 | 评分口径冻结；独立会话证据 | open |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 需求基线/访谈/G0/CodeGraph/复用 | 必答 | Partial | 需求已确认；实现待 Phase 3（REQ-1..REQ-20） |
| 2 | 领域与数据模型 | 基线/ledger/版本/哈希实体 | 必答 | Partial | Q2 已答授权；结构待 Phase 1 设计 |
| 3 | 交互与 UX 流程 | 宿主原生提问/确认/暂停恢复 | 条件 | Partial | REQ-11/REQ-14；仅协议层 |
| 4 | 非功能质量属性 | 不可绕过/预算/隔离/恢复 | 必答 | Partial | 现有 decision/context 预算 |
| 5 | 集成与外部依赖 | CodeGraph CLI/MCP、宿主适配器 | 必答 | Partial | 6 适配器 + 5 P1；自动生命周期缺 |
| 6 | 边界与失败处理 | 伪造确认/跳阶段/Worker 绕过/恢复绕过 | 必答 | Missing | 假设 A5/A7 + 问题 Q5 |
| 7 | 约束与权衡 | 不重定义六阶段/不改上游技能/不伪造 | 必答 | Clear | proposal 范围外 |
| 8 | 术语与一致性 | 基线/ledger/DoR/drift 术语入表 | 必答 | Partial | docs/glossary.md 待补新术语 |
| 9 | 完成信号 | RA01–RA15 + CB01–CB15 | 必答 | Partial | CB 条款已取得；当前 0 PASS/1 PARTIAL/12 FAIL/2 NE（evidence/cb-acceptance-map.md） |
| 10 | 占位符/模糊表述 | 本文件与 proposal 无待填 | 必答 | Partial | 假设 A3；CB 项显式登记为阻塞，不伪装已覆盖 |

## 2′. 歧义扫描（未知度 high，强制）

| A-id | 模糊表述 | 两种解读 | 选定 | 依据 | 示例（输入→期望） |
|------|---------|---------|------|------|-------------------|
| AMB-1 | “Phase 2 详细设计” | (a) 改冻结阶段职责 (b) 把详细设计活动放进现有 Phase 1/2 | 暂取 (b)，待 Q1 确认 | AGENTS.md 阶段权威 + 指令“不得重定义六阶段” | “Phase 2” → 仍指方案质检 |
| AMB-2 | “自动加载 CodeGraph” | (a) 自动安装+写索引 (b) 只用已有索引 | 暂取 (a) 但需 Q2 授权 | 指令 §6.2“正常启动不应要求 --codegraph” | 无索引 → 自动 init 或明确 blocked |
| AMB-3 | “用户确认” | (a) Agent 写 Markdown 字段 (b) 宿主真实响应 | 取 (b) | 指令 §12.3/§14.3 | `confirmed: true` → 拒绝 |

## 2″. 示例映射

| 场景 | 输入 | 期望行为（可核对） |
|------|------|-------------------|
| 模糊需求 | “给告警加智能诊断” | 不直接设计；先查已有告警/诊断能力并提问 |
| 技术方案当需求 | “加 Redis 缓存” | 先确认业务目标；已明确的技术约束不重复质疑 |
| 伪造确认 | 手写 `user_confirmed: true` | G0 拒绝；决策无 response/trust 证据 |
| 直接 Worker | 跳过 G0 跑 Phase 3 | 门禁拒绝；pending phase0 决策阻塞 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设 | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|----------|--------|
| Q1 | Phase 映射以冻结六阶段还是指令 §十七 为准？ | 阶段接线 | spec/design | 5 | 2 | 10 | 改阶段⇒重定义六阶段 | 活动映射⇒保持冻结契约 | 冻结六阶段 | 用户明确 | A1 已确认 | P0 |
| Q2 | 是否授权目标仓自动 codegraph init？ | CodeGraph 生命周期 | design/contract | 5 | 3 | 15 | 授权⇒默认参与 | 不授权⇒人工 init 且 blocked | 授权+consent | 用户明确 | A2 已确认 | P0 |
| Q3 | CB01–CB15 与原始指令原文在哪？ | 范围闭包 | spec/test | 5 | 1 | 5 | 提供⇒可验收 | 缺失⇒闭包不成立 | 已提供全文 | 用户明确 | A3 已验证 | P0 |
| Q4 | 哪些宿主可真实交互验收？ | 验收环境 | test | 4 | 3 | 12 | 列出⇒逐宿主证据 | 不列⇒其余 NE | 仅 ZCode | 用户明确 | A4 已确认 | P0 |
| Q5 | 新 G0 是否追溯存量 change？ | 上线策略 | design/ops | 4 | 2 | 8 | 追溯⇒存量回炉 | 不追溯⇒grandfather | 不追溯 | 用户明确 | A7 已确认 | P1 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 冻结六阶段优先于指令 §十七 表述 | AGENTS.md 权威 | 需重定义阶段 | Q1 裁决 | product-manager | open | 本 change |
| A2 | 授权后可自动 codegraph init | 指令 §6.2 | 只能人工 init | Q2 裁决 | architect | open | 本 change |
| A3 | CB 原文可取得且与冻结契约一致 | 指令引用 | 闭包不成立 | Q3 提供 | product-manager | open | 本 change |
| A4 | 只对实际安装宿主出证据 | 本机仅 ZCode | 伪造风险 | Q4 列出 | testing-integration | open | 本 change |
| A5 | 需求基线复用 Decision Store | gate.py 已实现 | 需另建存储 | Phase 1 设计评审 | architect | open | 本 change |
| A6 | 新判据先 advisory 后 fatal | ADVISORY_CHECKS | 过早阻断存量 | 负样本 | project-manager-senior | open | 本 change |
| A7 | 新 G0 不追溯存量 change | 不推倒重来 | 存量误判 drift | Q5 裁决 | agents-orchestrator | open | 本 change |
| A8 | `--codegraph` 可默认开启但保留降级 | 指令 §6.2 | 静默失败 | 负样本 | architect | open | 本 change |
| A9 | 无 git 目标仓 worktree 隔离 N/A | Worktree 依赖 git | 无法隔离 | 设计评审 | backend | open | 本 change |
| A10 | 现有预算近似可用于访谈注入 | context budgets | 预算失真 | 预算测试 | backend | open | 本 change |
| A11 | 三个存量 change 不回炉 | 不推倒重来 | 状态混乱 | 恢复测试 | agents-orchestrator | open | 本 change |
| A12 | 需求对抗仍由独立 subagent 执行 | 铁律 2 | 自查自签 | 独立证据 | project-manager-senior | open | 本 change |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 阶段映射 | 活动映射到现有六阶段（冻结契约优先） | 用户 | spec/design | decided |
| D2 | 需求基线 | 带版本+哈希，绑定 L3 决策 | 用户 | spec/design | decided |
| D3 | G0 位置 | Phase 1 入口强制；不追溯存量 change | 用户 | spec/contract | decided |
| D4 | CodeGraph 默认 | 默认参与 + 一次性 consent | 用户 | design/ops | decided |
| D5 | 宿主证据 | 只对实际安装宿主出证据（本次仅 ZCode） | 用户 | test/ops | decided |
| D6 | 变更失效 | 需求版本驱动失效链 | Agent 推断 | spec/design | open |

## 6. DoR

- [x] 网格无未处置 Missing（每项已指向问题卡/假设）
- [x] 高影响问题已关闭（Q1–Q6 均已答；源材料齐备）
- [x] 假设有影响与验证
- [x] 验收可测（RA01–RA15）
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 指标 | 计数 | 清单（可写「无」） |
|------|------|-------------------|
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |
