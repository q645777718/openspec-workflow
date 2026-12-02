# Clarify: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`
**Owner**: product-manager
**状态**: `dor-ready`

> Phase 0 澄清工作纸。light 狗粮：在 Cursor 上验证 SDD e2e（G0→G5）。

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | integration |
| 风险等级 | low |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述, 集成与外部依赖 |
| 可 N/A 维度及理由 | 领域与数据模型: 无持久化业务实体；交互与 UX 流程: 无终端用户产品 UI；非功能质量属性: 不改 perf/SLO |
| 本轮问题预算 | 5 |
| 停止条件 | Q1–Q5 关闭且 DoR 勾齐；暴露主线洞则停住另开修复 change |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 工作流维护者 amireux 在 Cursor 宿主验收 SDD 流水线 | 用户 |
| 成功标准（可度量） | G0→G5 归档完成；≥1 次 Phase 3 前 H1 `decision_ctl respond`；证据可复跑 | 用户 |
| 非目标 | 业务功能；quarantine 三载体补归档；ZCode H3 弹窗验收 | 用户 |
| 硬约束 | Cursor H1 fallback；默认不改主线；不新增可执行代码；不 git commit/push（除非另说） | 用户 |

## 0″. 意图理解卡（Intent Preflight · 轻量变更的最小记录）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 在 Cursor 上完成一次 light 狗粮 e2e，证明 SDD 流水线可用 | 用户确认 | REQ-1 |
| 用户 / 角色 | 工作流维护者（amireux） | 用户确认 | approval-profile |
| 核心流程与范围 | 开 change → G0→G5 归档；Phase 3 前 H1 决策；实现=复跑既有脚本 | 用户确认 | Q1–Q4 |
| 明确约束 | H1 fallback；不改主线；无新可执行代码；不 commit/push（除非另说） | 用户确认 | Q2/Q3 |
| 非目标（不擅自扩展） | 不新增业务功能；不补 quarantine 归档；不做 ZCode H3 | 用户确认 | requirements-decomposition |
| 已确认事实 | profile READY cursor/fallback/amireux；`flow_gate start` PASS；无活动 change 冲突 | 仓库事实 | `.flow/approval-profile.json`；`.flow/route.json` |
| Agent 推断（待验证） | 无（已核对：关键推断已由 Q1–Q4 关闭） | N/A | — |
| 待确认假设 | 无未决假设（A-1..A-3 已确认/已接受） | 假设 | assumptions.md |
| 未决决策 | 无（已核对：Q1–Q5 均 closed） | N/A | open-questions.md |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 均为否 | 仓库事实 | risk-profile.md |
| 验收条件 | workpad G0–G5 pass+verified；evidence 含命令+输出；archive 成功；≥1 H1 respond | 用户确认 | REQ-1 / REQ-5 |
| 测试维度 | normal / exception / boundary；extreme N/A；distributed N/A | 用户确认 | test-strategy.md |
| 风险档位与证据 | light；信号表均为否；flow_gate 复核一致 | 仓库事实 | risk-profile.md |

**提问记录（只列会改变结果的）**

| Q-id | 问题（一次一个） | 会改变什么（business / architecture / risk / acceptance） | 不同答案的后果 | 状态 |
|------|------------------|-----------------------------------------------------------|----------------|------|
| Q1 | e2e 完成最小定义？ | acceptance | A=G0–G5；B=到 G3；C=到 G2 | 已答（A） |
| Q2 | 主线改动策略？ | architecture / risk | A=不改主线另开洞；B=允许最小主线修 | 已答（A） |
| Q3 | G3 切片落点？ | architecture / acceptance | A=复跑脚本；B=change 内 harness；C=必须主线 diff | 已答（A） |
| Q4 | H1 决策插点？ | acceptance | A=Phase3 前；B=Phase0；C=Phase5 前 | 已答（A） |
| Q5 | 结束 Phase 0？ | acceptance | A=进 Phase1；B=继续问 | 已答（A） |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 工作流维护者 / SDD 主 Agent |
| 任务/旅程 | Cursor 宿主上跑通 SDD 六阶段狗粮 |
| 数据与实体 | change 产物、workpad、decision store、evidence |
| 接口/集成 | flow_gate / verify.py / decision_ctl / intent_gate bootstrap |
| 质量属性 | 门禁可复跑；未批不得推进；证据诚实 |
| 约束 | light；H1；不改主线；无新可执行代码 |
| 未知 | 无（已核对：Q1–Q5 关闭） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-1 | 在 Cursor 上完成 SDD 狗粮 e2e（G0→G5 归档）并留下可复跑证据 | 用户 | P0 | workpad 五门 + archive 目录 | open |
| REQ-2 | 实现切片最小化：只为过门禁与证据，不扩业务功能 | 用户 | P0 | Out of Scope / 无业务 capability | open |
| REQ-3 | 默认不修改主线；暴露洞停住并另开修复 change | 用户 | P0 | diff 无主线业务改；Confusions 登记 | open |
| REQ-4 | G3 切片=复跑既有仓内脚本；本 change 只落证据与台账 | 用户 | P0 | evidence/ 命令+输出；无新可执行代码 | open |
| REQ-5 | Phase 3 前 ≥1 次 Cursor H1 `decision_ctl respond`；未批不得派发 | 用户 | P0 | `.decisions/` 记录 + evidence | open |

## 2. 覆盖网格

> 状态 ∈ {Clear, Partial, Missing}。适用性 ∈ {必答, 条件, N/A}；N/A 必须在证据/处置给理由。

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | G0→G5 狗粮范围与非目标是否说清 | 必答 | Clear | clarify §0′/§1′；requirements-decomposition |
| 2 | 领域与数据模型 | 是否引入业务实体/持久化模型 | N/A | Clear | N/A: 无业务领域模型；仅流水线验证产物 |
| 3 | 交互与 UX 流程 | 是否改变终端用户产品 UI | N/A | Clear | N/A: 无产品 UI；仅 Agent↔人类 chat 审批 |
| 4 | 非功能质量属性 | 是否改 perf/SLO/容量 | N/A | Clear | N/A: light 狗粮不改运行时性能目标 |
| 5 | 集成与外部依赖 | Cursor H1 / flow_gate / decision_ctl 依赖是否说清 | 必答 | Clear | approval-profile；Q4；decision_ctl probe |
| 6 | 边界与失败处理 | 未批推进、主线洞、门禁失败如何处置 | 必答 | Clear | Q2=A；REQ-3/5；blocked/另开 change |
| 7 | 约束与权衡 | H1、不改主线、无新代码等硬约束 | 必答 | Clear | Q2/Q3；方向锚硬约束 |
| 8 | 术语与一致性 | 是否引入新机制术语 | 条件 | Clear | 复用 glossary；无新造同义词 |
| 9 | 完成信号 | G0–G5 + H1 respond + archive 是否可判定 | 必答 | Clear | Q1=A；REQ-1/5 |
| 10 | 占位符/模糊表述 | 是否残留待定占位 | 必答 | Clear | open-questions 无 open；无 TODO 占位 |

## 2′. 歧义扫描

> N/A: 未知度 low 且风险 low；关键决策已由 Q1–Q5 用户明确选择关闭。

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-1 | Cursor 上完整跑通并归档 | WHEN 各阶段 exit 满足 THEN workpad 写入对应 G 门禁 pass+verified 且最终 archive | 无 | AS-E2E-1 |
| REQ-5 | Phase3 前必须真实 H1 批准 | WHEN decision 仍 PENDING THEN 不得派发 Phase3 复跑 | 无 | AS-H1-1 |
| REQ-3 | 主线洞不硬改 | WHEN verify/fatal 暴露实现洞 THEN 停住登记并另开修复 change | 无 | Non-Goal: 本轮不修主线 |

## 3. 问题卡

无待澄清问题（理由：Q1–Q5 均已由用户明确选择关闭；共同理解已确认）。

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 默认不改主线即可推进 e2e；洞则另开修复 change | 用户明确选择 Q2=A | 本轮无法过 G2/G3 形状 | 本轮 diff；workpad Confusions | product-manager | validated | 2026-12-02 |
| A2 | Cursor 保持 H1 fallback，不声称弹窗 | decision_ctl probe + profile | 假冒 H3 导致证据不诚实 | `decision_ctl probe --host cursor` | product-manager | validated | 2026-12-02 |
| A3 | G3 切片=复跑既有脚本并只产证据即可满足本轮约定 | 用户明确选择 Q3=A | 仍可能被 fatal 形状挡住 | Phase3 evidence；若挡则按 A1 | product-manager | validated | 2026-12-02 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | e2e 完成定义 | G0→G5 + ≥1 H1 respond + 最小切片 | 用户 | spec / design / test | decided |
| D2 | 主线改动策略 | 默认不改；洞→另开修复 change | 用户 | design / ops | decided |
| D3 | G3 实现切片 | 复跑既有脚本；无新可执行代码 | 用户 | design / AS / test | decided |
| D4 | H1 决策插点 | 进入 Phase 3 之前 | 用户 | contract / ops | decided |
| D5 | Phase 0 出口 | 共同理解成立，进入 Phase 1 | 用户 | design / ops | decided |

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
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |
