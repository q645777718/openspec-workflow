# 需求拆解文档: workflow-final-hardening-and-acceptance

**需求源模式**: B（用户指令文档：最终工程收敛、缺陷修复及独立验收）
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/adr/` + `scripts/wf`

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 审计证据完整性 | verify 必须证明真实运行与证据 | P0 |
| BP2 | 默认强制能力 | 新 change 自动启用适用能力 | P0 |
| BP3 | 需求门禁防绕过 | 配置/入口不得关闭 | P1 |
| BP4 | 成本治理 | Token + 金额双预算、幂等 | P1 |
| BP5 | 复用真实性 | 符号证据与查询证据 | P1 |
| BP6 | 审批可信边界 | 绑定、防重放、剩余风险 | P1 |
| BP7 | 上下文隔离 | 强制隔离不可覆盖 | P1 |
| BP8 | 访谈/CodeGraph/宿主/恢复/E2E | 接线与证据 | P1 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注 |
|----|---------------------|------------------|--------|----------|----------|-----------|
| IX1 | verify 收到不完整 run-dir | 返回 INCOMPLETE/FAIL，不宣称验收通过 | 审计 | 交付验收 | 缺文件 ⇒ FAIL | REQ-FH02 |
| IX2 | 模型返回 usage | 按价格表结算并提交账本 | 运行时 | 成本治理 | 缺价格 ⇒ 拒绝或 estimate | REQ-FH01 |
| IX3 | 新建 change | 写入强制能力 profile | new_change | 门禁 | 写失败 ⇒ 不创建 | REQ-FH03 |
| IX4 | Phase 3 候选生成 | 用符号证据校验复用 | 实现 | 复用校验 | 仅注释 ⇒ FAIL | REQ-FH04 |
| IX5 | 专家提出核心决策 | 持久化 + 宿主交互 + 响应校验 | 专家 | 决策代理 | 未真实响应 ⇒ 阻塞 | REQ-FH07 |
| IX6 | Phase 4 进入 | 强制 FRESH_CONTEXT | 阶段策略 | 上下文治理 | 显式弱化 ⇒ 拒绝 | REQ-FH08 |

- [ ] 无跨能力联动 —— 理由：不适用（本 change 明确跨能力）

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| run.json / audit.jsonl / evidence.json / cost-ledger.json | workflow_run | workflow_ctl verify | 验收输入 |
| capability policy | flow_gate | 阶段/入口 | fail-closed |
| query evidence | code_assets.record_search | verify_applied | 执行层写入 |
| decision response | 宿主适配器 | 决策门禁 | nonce + 哈希绑定 |

## 4. 业务约束

- 普通配置不得关闭冻结工程约束。
- 缺价格不得伪造真实费用。
- 未获真实响应不得推进。

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 收紧默认影响历史 change | 历史流程被阻塞 | legacy profile + 迁移策略 |
| 符号分析误判动态调用 | 复用误判 | 低置信降级人工评审 |
| 同机伪造审批 | 审批不可信 | 绑定+防重放+剩余风险登记 |

## 6. Non-Goals

- 不新增服务/专家/第二状态源。
- 不把 NOT_EVALUATED 转 PASS。

## 7. 业务落地映射（强制）

| ID | 业务结果 | 方案机制 | VM/样本映射 |
|----|----------|----------|------------|
| BL1 | 空证据不可过审计 | run 元数据 + 必需文件 + 哈希链 | FHC-R2-1/2/3；AS-FH02-1/2 |
| BL2 | 预算不可突破 | 价格表 + reserve/commit + verify cost | FHC-R3-1/2/3；AS-FH01-1/2/3/4 |
| BL3 | 门禁不可关 | capability policy + 主入口 | FHC-R1-1/2；AS-FH03-1/2 |
| BL4 | 复用必须真实 | 去注释/字符串 + 符号证据 | FHC-R5-1..4；AS-FH04-1/2 |
| BL5 | 审批不可伪造 | nonce + 哈希绑定 + trust | FHC-R8-1/2；AS-FH07-1 |
| BL6 | 隔离不可覆盖 | 强制隔离优先 | FHC-R9-1；AS-FH08-1 |
| BL7 | 复用查询真实 | 执行层记录查询证据 | FHC-R6-1/2；AS-FH05-1 |
| BL8 | 访谈/认知/宿主/恢复/回归可验收 | 主入口接线 + 三态结论 | FHC-R10-1…R14-2；AS-FH09-1…AS-FH13-1 |

## 8. 必填澄清维度（Phase 0）

| 维度 | 结论 / 处置 | 证据落点 |
|------|-------------|----------|
| 业务解释歧义 | 已以用户指令为准；模糊词转 A-1/A-2 | clarify §2′ |
| 意图理解 | 已填意图卡 | clarify §0″ |
