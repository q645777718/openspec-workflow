# Clarify: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**Owner**: `product-manager`（主 Agent 汇总）
**状态**: `dor-ready`

> Phase 0 澄清工作纸。需求来源 = 用户提供的《OpenSpec Workflow 最终工程收敛、缺陷修复及独立验收指令》（2026-11-30），由用户明确要求直接执行。

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | bugfix |
| 变更面 | API, data, async, integration, auth, perf |
| 风险等级 | high |
| 未知度 | medium |
| 必答维度 | 功能范围与行为, 领域与数据模型, 非功能质量属性, 集成与外部依赖, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 本变更无 UI，交互面仅为宿主弹窗/CLI，由 API/集成维度覆盖；术语与一致性: 复用 docs/glossary.md 既有术语，不新增机制术语（已核对 docs/glossary.md） |
| 本轮问题预算 | 1（仅审批通道 bootstrap 需要用户裁定；其余均可由仓库/测试裁决） |
| 停止条件 | 缺真实宿主/Java 项目/独立会话能力时记 NOT_EVALUATED，不伪造 PASS；需要核心业务取舍时转 blocked |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 使用 /sdd 启动 SDD 的工程师；目标仓为真实存量项目（Java 等） | 用户 |
| 成功标准（可度量） | 7 个已确认缺陷全部关闭；空证据/超预算/绕过门禁必须返回 FAIL；默认新 change 强制适用能力；回归可复跑 | 用户 |
| 非目标 | 不推倒重来；不扩充架构/专家数；不重复实现已有模块；不用改提示词代替源码；不降验收标准；不删测试/弱化断言 | 用户 |
| 硬约束 | 保留 A01—A12 / CB01—CB15 / RA01—RA15；所有修复接入实际工作流入口；新增控制点满足「产物+校验+门禁+正反样本+责任角色」五项闭环 | 用户 |

## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 让已存在的能力在正常 /sdd 使用中真正生效：默认门禁不可关、空证据不可过审计、成本超限拦截、复用证据不可伪造、审批可信边界明确，并以可追溯证据完成收敛验收 | 用户确认 | REQ-FH01..FH13 / requirement-trace.md |
| INT-2 用户目标 / 业务结果 | 不新增架构能力，只修复默认接线、校验真实性、成本/审计确定性与审批边界 | 用户确认 | REQ-FH03 / 非目标 |
| 用户 / 角色 | 工程师经 /sdd 驱动；裁判为独立评审（Phase 2/4）；审批人为项目所有者（本机会话自述身份） | 用户确认 | 审批 bootstrap READY（reviewer=session-user） |
| 核心流程与范围 | /sdd → Phase0 意图预检/需求访谈 → G0 → Phase1 设计/复用 → G2 → Phase3 实现/测试 → G4 审查 → G5 归档；本轮覆盖 7 缺陷 + 6 风险 + E2E + 回归 + 独立验收 | 用户确认 | WORKFLOW.md；FH01—FH12 |
| 明确约束 | 不推倒重来；禁止通过配置关闭强制门禁；禁止 mock 冒充真实；禁止开发报告 PASS 代替独立验收；修复必须进主入口；保留 A/CB/RA 契约 | 用户确认 | 指令 §二；REQ-FH03 |
| 非目标（不擅自扩展） | 不新增专家/技能数量；不新建第二状态源；不为未定义通道造名；不把 NOT_EVALUATED 转 PASS；不强制第二位人工评审 | 用户确认 | 指令 §二 全局约束 1–14 |
| 已确认事实 | 仓库已具备 workflow_ctl/workflow_run/wf.audit/flow_gate/req_ctl/decision_ctl/Cline runtime/CodeGraph 生命周期，且存在已确认缺陷样本 | 仓库事实 | scripts/workflow_ctl.py, scripts/wf/audit.py, scripts/flow_gate.py, scripts/req_ctl.py, scripts/decision_ctl.py |
| Agent 推断（待验证） | BUG-01..07 在当前源码仍可复现；FRESH_CONTEXT 显式参数可覆盖强制隔离；缺真实宿主/远端时会记 NOT_EVALUATED | Agent 推断 | 验证方式：复现脚本 + tests/ 定向 pytest；见 Phase 3 证据 |
| 待确认假设 | A-1 金额预算以「供应商 Usage × 显式价格表」为保守上限；A-2 Java 复用校验以 AST/符号证据为准，动态机制降级为人工评审 | 假设 | assumptions.md |
| 未决决策 | 除审批 reviewer 外，核心业务决策均已由用户指令给出；Q1 已答（reviewer=session-user，审批通道 READY） | 用户确认 | open-questions.md（无新增阻塞项） |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 接口: 是（verify 退出码/JSON 语义）；数据: 是（成本账本/证据索引）；安全: 是（审批凭据）；权限: 是（门禁配置）；性能: 否（无热路径变更）；并发·分布式: 是（预算预留竞争/恢复幂等）；故障恢复: 是（崩溃点恢复） | 仓库事实 | risk-profile.md（signals 全表） |
| 验收条件 | 反向样本（空目录 / budget 1 实际 2 / 删除 requirement_hardening / 注释字符串冒充复用 / executed=true 伪造查询）全部 FAIL；正向合法样本 PASS；回归通过 | 用户确认 | acceptance-samples.md / requirement-trace.md |
| 测试维度 | normal, exception, boundary, extreme, distributed；并发预算竞争与恢复重复计费单列 distributed 推导 | 用户确认 | test-strategy.md §4‴ |
| 风险档位与证据 | high：安全/权限/计费/并发/不可逆门禁多信号命中，证据链 risk-profile.md | 仓库事实 | risk-profile.md |

**提问记录（只列会改变结果的）**

| Q-id | 问题（一次一个） | 会改变什么（business / architecture / risk / acceptance） | 不同答案的后果 | 状态 |
|------|------------------|-----------------------------------------------------------|----------------|------|
| Q1 | 审批 reviewer 记为谁、本轮是否全量 17 项？ | acceptance | 全量 = 长周期且缺环境项 NOT_EVALUATED；P0+P1 = 本会话内可闭环 | 已答（session-user + 全量） |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 使用 /sdd 的工程师；Phase 2/4 裁判；项目所有者（审批人） |
| 任务/旅程 | 启动 SDD → 自动认知项目/加载 CodeGraph → 需求访谈与对抗 → G0 → 设计与复用分析 → 实现与测试 → 独立审查 → 归档 |
| 数据与实体 | run 目录（audit.jsonl / evidence.json / cost-ledger.json）、任务图、决策记录、需求 store、项目画像/架构画像 |
| 接口/集成 | workflow_ctl / workflow_run / flow_gate / req_ctl / decision_ctl / Cline runtime / 宿主决策适配器 |
| 质量属性 | 证据可复算、成本不超限、门禁不可绕过、审批不可伪造、恢复幂等 |
| 约束 | 保留 A/CB/RA 冻结契约；不改测试取 PASS；不新建并行状态源 |
| 未知 | 真实 Java 存量项目、多宿主真实交互、独立会话能力在本环境是否可用（不可用记 NOT_EVALUATED） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-FH01 | Token 与金额预算同时生效；金额不得无条件零记账；超限 verify FAIL | 用户 | P1 | budget=1/actual=2 时 `workflow_ctl verify` 退出 1 且 problems 含 cost | mapped |
| REQ-FH02 | 空/缺失/不完整审计证据不得通过 verify；区分未开始/运行中/失败/完成但证据不全/通过 | 用户 | P0 | 不存在 run-dir 时退出 1；合法完整运行退出 0 | mapped |
| REQ-FH03 | 新建 SDD change 默认强制适用工程能力，普通配置不得关闭 | 用户 | P0 | 删除 codebase_aware 字段后 gate 仍执行或明确 blocked | mapped |
| REQ-FH04 | 复用校验区分注释/字符串/import/类型声明与真实符号引用/调用/注入/继承 | 用户 | P1 | `// CurrencyFormatter` 样本 ok=false；真实调用 ok=true | mapped |
| REQ-FH05 | 复用查询证据可追溯：query_id/target/fingerprint/工具/结果哈希/候选/责任专家 | 用户 | P1 | 仅 `executed=true` 的 NEW 决策被拒 | mapped |
| REQ-FH06 | 需求对齐门禁不可由普通配置关闭；主入口拒绝绕过 | 用户 | P1 | 删除 requirement_hardening / 直跳 Phase1 / 恢复入口绕过均被拒 | mapped |
| REQ-FH07 | 人工审批可信边界：真实宿主响应绑定 decision/run/input hash，防重放与跨任务复用，剩余风险如实登记 | 用户 | P1 | 伪造审批 JSON / 重放 / 跨 run 复用全部被拒；identity_verified 如实 | mapped |
| REQ-FH08 | 强制独立评审上下文隔离不可被显式策略覆盖 | 用户 | P1 | strategy_for(4, reviewer, explicit=ARTIFACT_ONLY) 返回 FRESH_CONTEXT | mapped |
| REQ-FH09 | /sdd 主动盘清需求（场景 A–I），复杂深访、简单不拖慢、沉默不等于同意 | 用户 | P1 | Phase0 编排接线 + 场景证据（缺真实用户时 NOT_EVALUATED） | mapped |
| REQ-FH10 | CodeGraph 全阶段真实消费并留查询/输入/决策证据 | 用户 | P1 | 各阶段 flow_gate 产物含 codegraph 生命周期与消费记录 | mapped |
| REQ-FH11 | 全宿主核心决策接线真实可用，不支持的宿主显式降级/NOT_EVALUATED | 用户 | P1 | 适配器注册+可发现+可发起+可恢复；ZCode 真弹窗证据 | mapped |
| REQ-FH12 | 多 Agent 故障恢复与幂等：候选不丢、不重复计费/提交/合并/副作用 | 用户 | P1 | 故障注入样本 + 恢复后 DAG 与审计一致 | mapped |
| REQ-FH13 | 正式全量回归 + 证据复核 + 独立验收报告 | 用户 | P1 | pytest 全量结果 + FH01—FH12 矩阵 + 独立验收结论 | mapped |
| REQ-A | 保留 A01—A12 冻结契约（若编号不同以原始契约为准） | 用户 | P0 | acceptance-matrix.md A 系列全表 | mapped |
| REQ-CB | 保留 CB01—CB15 项目认知/CodeGraph 验收 | 用户 | P0 | acceptance-matrix.md CB 系列全表 | mapped |
| REQ-RA | 保留 RA01—RA15 需求深度对齐验收 | 用户 | P0 | acceptance-matrix.md RA 系列全表 | mapped |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 7 缺陷 + 6 风险 + E2E/回归/独立验收是否说清 | 必答 | Clear | 指令 §四—§十九；REQ-FH01—FH13 |
| 2 | 领域与数据模型 | run 元数据/账本/证据索引/决策库字段是否说清 | 必答 | Clear | scripts/wf/audit.py；REQ-FH01/02/05/07 |
| 3 | 交互与 UX 流程 | 宿主弹窗/CLI 决策路径 | N/A | Clear | N/A: 本变更无 UI，交互由 decisions 适配器与 CLI 覆盖 |
| 4 | 非功能质量属性 | 成本上限、幂等、恢复、审计可复算 | 必答 | Clear | REQ-FH01/12；test-strategy.md §4‴ |
| 5 | 集成与外部依赖 | Cline runtime / CodeGraph / 多宿主适配器 | 必答 | Partial | 适配器注册与降级已定义；真实远端依赖环境，缺失记 NOT_EVALUATED |
| 6 | 边界与失败处理 | 空目录/超时/取消/崩溃/重放/篡改 | 必答 | Clear | acceptance-samples.md 反向样本清单 |
| 7 | 约束与权衡 | 不扩容、不改测试、保守成本上限、动态复用降级人工评审 | 必答 | Clear | 指令 §二；assumptions.md A-1/A-2 |
| 8 | 术语与一致性 | 复用 docs/glossary.md 机制术语 | N/A | Clear | N/A: 已核对 docs/glossary.md，不新增术语 |
| 9 | 完成信号 | FH01—FH12 的 PASS/FAIL/NOT_EVALUATED 三态判据 | 必答 | Clear | acceptance-matrix.md；independent-acceptance-report.md |
| 10 | 占位符/模糊表述 | 指令中「保守上限」「合理查询」等是否可判定 | 必答 | Partial | A-1/A-2 将模糊词转为可执行判据；剩余模糊项登记 open-questions.md |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口（原文 / 代码事实） | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置（Q-id / A-id / 接受） |
|---|--------|------------------------------|----------------|------------------------|---------------------------|
| 1 | 度量 | 「保守上限估算」vs 真实账单 | 无供应商账单时只能估算 | WHEN 缺真实 usage 价格 THEN 以显式 price table 估算并标 estimate=true，verify 接受但标 source | 接受 A1（即 A-1） |
| 2 | 失败语义 | 「模型成功但候选失败」是否计费 | 调用已发生 vs 交付未完成 | WHEN 模型返回 usage 且候选被拒 THEN 提交已消耗成本，不 release | 接受 A3（即 A-3） |
| 3 | 边界 | 「运行中校验」vs「最终验收」 | 同一 verify 承担两义 | WHEN run 未结束 THEN 只做运行中完整性检查，不宣称最终验收 | 接受 A4（即 A-4） |
| 4 | 所有权 | Worker 与审批边界 | 同机同权限可读凭据 | WHEN Worker 写审批 JSON THEN 拒绝，除非宿主响应绑定校验通过 | 接受 A5（即 A-5） |
| 5 | 时序 | 恢复时重复事件 | 幂等键缺失会双记账 | WHEN 同 run 同调用重复 usage THEN 只记一次 | 接受 A6（即 A-6） |

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-FH02 | 空证据必须 FAIL | WHEN run-dir 不存在 THEN verify 退出 1 | 无 | AS-FH02-1 |
| REQ-FH01 | 金额超限必须 FAIL | WHEN budget_cost=1 committed=2 THEN verify 退出 1 | 无 | AS-FH01-1 |
| REQ-FH03 | 缺能力配置仍强制 | WHEN 新建 change 后删除 codebase_aware 字段 THEN gate 仍执行 | 无 | AS-FH03-1 |
| REQ-FH04 | 注释不算复用 | WHEN 候选仅注释出现组件名 THEN ok=false | 无 | AS-FH04-1 |
| REQ-FH05 | 查询证据不可只填 executed | WHEN searches 仅 executed=true THEN NEW 决策被拒 | 无 | AS-FH05-1 |
| REQ-FH06 | 需求门禁不可关 | WHEN 删除 requirement_hardening THEN G1 仍执行并 block | 无 | AS-FH06-1 |
| REQ-FH08 | 强隔离不可被显式覆盖 | WHEN explicit=ARTIFACT_ONLY 且 phase4 reviewer THEN 返回 FRESH_CONTEXT | 无 | AS-FH08-1 |
| REQ-A | 原 A 契约复核 | WHEN 复核 A01—A12 THEN 每项有 PASS/FAIL/NOT_EVALUATED | 无 | acceptance-matrix.md |
| REQ-CB | 原 CB 契约复核 | WHEN 复核 CB01—CB15 THEN 每项有结论 | 无 | acceptance-matrix.md |
| REQ-RA | 原 RA 契约复核 | WHEN 复核 RA01—RA15 THEN 每项有结论 | 无 | acceptance-matrix.md |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | reviewer 身份与本轮范围 | acceptance | proposal/tasks/workpad | 5 | 1 | 5 | 本人 reviewer：可即时推进 | 指定他人：需等待 | 本人 + 全量 17 项 | 用户明确 | 本人 + 全量 | P0 |
| Q2 | 真实 Java/多宿主/独立会话是否可用 | acceptance | acceptance-matrix | 4 | 3 | 12 | 可用：可做真实 E2E | 不可用：NOT_EVALUATED | 待确认 | 系统现状 | 记 NOT_EVALUATED | P1 |

## 4. 假设

见 `assumptions.md`（A-1..A-6）。

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D-1 | reviewer 记为本机会话用户 | 采用 | 用户 | design / ops | decided |
| D-2 | 本轮执行全量 17 项 | 采用 | 用户 | spec / design | decided |
| D-3 | 缺失配置按强制能力处理 | 采用 | Agent 推断（用户指令授权） | design D1 | decided |
| D-4 | 强制隔离不可被显式弱化 | 采用 | 用户指令 | design D5 | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 指标 | 计数 | 清单（可写「无」） |
|------|------|-------------------|
| 漏问 | 0（已核对） | 无：缺陷范围由指令 §四—§十九 给出 |
| 加戏 | 0（已核对） | 无 |
