# Clarify: clarify-dispatch-parity

**Change**: `clarify-dispatch-parity`
**Owner**: `product-manager`
**状态**: `dor-ready`

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | integration, async |
| 风险等级 | medium |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 无 UI；领域与数据模型: 无业务实体 |
| 本轮问题预算 | 6 |
| 停止条件 | 正式入口成功链可复跑且交付物形状齐备 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 主 Agent 经 `/sdd` 公共入口推进澄清→派发 | 用户 |
| 成功标准（可度量） | 专项 20 测 + accept 退出 0；Phase3 implement rc=0 | 用户 |
| 非目标 | 自动识别遗漏验收标准；原生弹窗/账单 | 用户 |
| 硬约束 | 不削弱 codebase-aware / requirement_hardening；不手填 verified | 用户 |

## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 澄清派发入口与门禁语义对齐，堵住假绿 | 用户确认 | REQ-1..REQ-5 |
| 用户 / 角色 | 流水线维护者 / 主 Agent | 用户确认 | 本提案 |
| 核心流程与范围 | NEEDS_DECISION→回答→门禁前置→Phase3 正式派发→assemble→票验收 | 用户确认 | proposal §2 |
| 明确约束 | 保留已验收集合/单票/PASS 回归；基线 7a28417 | 用户确认 | 用户指令 |
| 非目标（不擅自扩展） | 遗漏验收标准自动识别；真实宿主弹窗与账单 | 用户确认 | proposal §6 |
| 已确认事实 | 基线提交已含集合/单票/PASS 修复；`/sdd` 请求 slim | 仓库事实 | HEAD 7a28417；SKILL.md |
| Agent 推断（待验证） | 无（已核对：成功链以夹具复跑为准） | Agent 推断 | evidence/formal-success-chain.json |
| 待确认假设 | A1 正式派发入口定义；A2 夹具非弹窗 | 假设 | assumptions.md |
| 未决决策 | 无（已核对：本轮两项任务已拍板） | 未知 | — |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 接口:否；数据:否；安全:否；权限:否；性能:否；并发·分布式:否；故障恢复:否 | 仓库事实 | risk-profile.md |
| 验收条件 | V-R1..V-R4 + DoD；accept 退出 0 | 用户确认 | specs Validation Matrix |
| 测试维度 | normal / exception / boundary；extreme N/A；distributed N/A: 无分布式 | 用户确认 | test-strategy.md |
| 风险档位与证据 | light；无高危信号 | 仓库事实 | risk-profile.md |

**提问记录（只列会改变结果的）**

| Q-id | 问题（一次一个） | 会改变什么 | 不同答案的后果 | 状态 |
|------|------------------|------------|----------------|------|
| Q1 | 遗漏验收标准是否本轮实施？ | acceptance | 是→扩大范围；否→另开 change | 已答：否 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 主 Agent / 流水线维护者 |
| 任务/旅程 | 澄清恢复 → 正式派发 → 票验收 |
| 数据与实体 | DecisionStore 记录、票 boundary、ticket-accept 标记 |
| 接口/集成 | flow_gate / decision_ctl / verify decision-consistency |
| 质量属性 | 可复跑、无假绿 |
| 约束 | 串行派发；不伪造 verified |
| 未知 | 原生弹窗行为（显式未验证） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |
|--------|----------|------|--------|----------|------|
| REQ-1 | 集合边界缺字段/空集/漂移分判；选择性继承 | 用户 | P0 | V-R1-1/2 CLI 反例 | done |
| REQ-2 | 单票 scoped 验收；change 级仍全量 | 用户 | P0 | V-R2-1 | done |
| REQ-3 | PASS 标记每次覆写；FAIL 使旧 PASS 失效 | 用户 | P0 | V-R3-1 | done |
| REQ-4 | 正式入口成功链 + 禁止 load_rules 掩盖 | 用户 | P0 | V-R4-1；formal-success-chain.json | done |
| REQ-5 | proposal/tasks/VM/DoD 齐备 | 用户 | P0 | verify specs/completion | done |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 四项修复 + 成功链范围已定 | 必答 | Clear | proposal §5 |
| 2 | 领域与数据模型 | 无业务实体 | 条件 | Clear | N/A: 工作流语义 |
| 3 | 交互与 UX 流程 | 无 UI | N/A | Clear | N/A: 无交互面 |
| 4 | 非功能质量属性 | 可复跑/无假绿 | 条件 | Clear | QAS in design |
| 5 | 集成与外部依赖 | DecisionStore / CodeGraph 门禁前置 | 条件 | Clear | parity_chain_fixture |
| 6 | 边界与失败处理 | 未补齐门禁非零；NEEDS_DECISION 分支 | 必答 | Clear | V-R4-1 B 样本 |
| 7 | 约束与权衡 | 不降 codebase-aware；夹具非弹窗 | 必答 | Clear | proposal §3/§6 |
| 8 | 术语与一致性 | workpad/drift/verified 用词 | 条件 | Clear | glossary |
| 9 | 完成信号 | 20 测 + accept + 证据链 | 必答 | Clear | DoD |
| 10 | 占位符/模糊表述 | 交付物无待填占位 | 必答 | Clear | 本轮补齐 |

## 2′. 歧义扫描

> N/A: 未知度 low 且风险 light，不强制深挖；关键歧义已由 Q1/A1 关闭。

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到 |
|---------|----------------|-------------------|----------|------|
| REQ-4 | 正式派发失败不得被后续 assemble 掩盖 | WHEN phase implement rc≠0 THEN accept 脚本必须失败 | 无 | V-R4-1 |
| REQ-1 | 空 boundary 不得宣称集合一致 | WHEN boundary={} THEN ticket-accept 失败 | 无 | V-R1-1 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 遗漏验收标准是否本轮实施？ | 范围边界 | proposal/spec | 5 | 1 | 5 | 本轮扩大实施面 | 另开 change | 本轮不做，另开 change | 用户明确 | 另开 change | P0 |

## 4. 假设索引

见 `assumptions.md`（A1、A2 均 validated）。

## 5. 决策账本

> 校验器按六列读取：ID / 决策 / 结论 / 来源 / 影响产物 / 状态。登记类型写入结论括号；boundary 为第 7 列。

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 | boundary |
|----|------|------|------|----------|------|----------|
| D1 | 实现路径 | 扩展 consistency + flow_gate（登记:用户确认） | 用户明确 | spec/design/test | decided | N/A |
| D2 | 成功判据 | phase implement rc=0；禁 load_rules 掩盖（登记:用户确认） | 用户明确 | spec/test | decided | N/A |
| D3 | 弹窗范围 | 夹具 terminal；原生未验证（登记:用户确认） | 用户明确 | ops/test | decided | N/A |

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
