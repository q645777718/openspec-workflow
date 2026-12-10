# 需求拆解文档: clarify-dispatch-parity

**需求源模式**: A（仓库路径：既有 DecisionStore / flow_gate / verify）+ 用户本轮收口指令  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/glossary.md`

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 集合边界一致性 | 缺字段/空集/漂移分判；选择性继承 | P0 |
| BP2 | 单票验收范围 | ticket-accept 仅扫本票 | P0 |
| BP3 | PASS 标记诚实 | 每次覆写；FAIL 覆盖旧 PASS | P0 |
| BP4 | 正式入口成功链 | NEEDS_DECISION→恢复→phase3 rc=0→assemble→票验收 | P0 |
| BP5 | 本 change 交付物 | proposal/tasks/VM/DoD | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注 |
|----|---------------------|------------------|--------|----------|----------|----------|
| IX1 | Phase0 待确认决策未关闭 | 公共入口返回 NEEDS_DECISION 并阻断推进 | 决策门禁 | 阶段组包 | 停在当前阶段 | REQ-4 |
| IX2 | 同一问题经夹具回答/审批恢复 | 允许继续组包并进入正式派发 | 决策门禁 | Phase3 派发 | 缺答则仍阻断 | REQ-4 |
| IX3 | 正式派发成功且票契约一致 | 同票验收可通过 | Phase3 派发 | 票验收 | 边界漂移则失败 | REQ-1/REQ-2/REQ-4 |

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| decision-consistency 核对 | DecisionStore + tickets | verify / ticket-accept | 集合分判 |
| flow_gate phase/action | 主 Agent / `/sdd` | 执行方规则包 | slim 公共入口 |
| ticket-accept 标记 | flow_gate | 复验 / 台账 | 覆写 PASS/FAIL |

## 4. 业务约束

- 不削弱 codebase-aware / requirement_hardening。
- 不手填 verified；不伪造原生弹窗。
- 遗漏验收标准自动识别不在本 change。

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| load_rules 假绿 | 掩盖正式派发失败 | accept 强制断言 phase rc=0 |
| 夹具冒充弹窗 | 过度宣称宿主可用性 | evidence 标注未验证 |
| 指纹在 openspec 写入后过期 | Phase3 误阻断 | finalize：reuse 后 refresh |

## 6. Non-Goals（可选）

- 自动识别遗漏验收标准
- 真实宿主弹窗与账单

## 7. 业务落地映射（强制 · 与构成深度表正交）

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A  

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|------------|
| BL1 | 集合约束不可被空 boundary 绕过 | selective inheritance + members 分判 | V-R1-1 / V-R1-2 |
| BL2 | 单票失败不影响他票通过，change 级仍可见 | ticket_id 过滤产物 | V-R2-1 |
| BL3 | 失败后旧 PASS 不再有效 | 标记每次覆写 | V-R3-1 |
| BL4 | 公共入口可跑通正式派发成功链 | 夹具补齐前置 + phase implement | V-R4-1；formal-success-chain |

## 8. 必填澄清维度（Phase 0）

| 维度 | 结论 / 处置 | 证据落点 |
|------|-------------|----------|
| 业务解释歧义 | 已扫描；Q1 关闭范围 | clarify §2′ / Q1 |
| 意图理解 | 已填 | clarify §0″ / requirement-trace |
