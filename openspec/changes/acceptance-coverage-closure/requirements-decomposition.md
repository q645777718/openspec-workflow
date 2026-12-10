# 需求拆解文档: acceptance-coverage-closure

**需求源模式**: A（既有 Validation Matrix / flow_gate / verify）+ 用户本轮五项行为与 S1–S7  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/glossary.md`

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 验收分母 | 已确认标准 ∪ 显式台账；禁缩分母 | P0 |
| BP2 | 证据充分性 | 入口/冲突/连续链误判拒绝 | P0 |
| BP3 | 完成入口 | accept-coverage 强制；done opt-in | P0 |
| BP4 | 缺口返工 | 幂等票 + 影响面重验 | P0 |
| BP5 | 可复跑 | 仓内脚本与证据 | P0 |

## 2. 跨能力业务交互（强制）

- [x] 无跨能力联动 — 理由：本变更仅工作流完成判定与脚本接线，不引入第二业务能力触发

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注 |
|----|---------------------|------------------|--------|----------|----------|----------|
| — | — | — | — | — | — | 整表 N/A（已勾选无联动） |

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| acceptance_closure 引擎 | 标准台账 + 证据 | accept-coverage / done | 逐项结论 |
| acceptance_ctl check | CLI | 验收脚本 / Agent | 与引擎同语义 |
| verify acceptance-closure | 接线检查 | CI / 自检 | advisory |

## 4. 业务约束

- 不削弱既有 fatal 门禁；不自填 verified；不伪造审批。
- 第一项旧 ledger 恢复失败不修。

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 历史 change 误伤 | done 全挂 | opt-in |
| 假绿 | 漏验放行 | S1–S4 固定场景 |
| 重复开票 | 噪声 | 幂等 ticket id |

## 6. Non-Goals

- 修复 clarify-dispatch-parity ledger 恢复
- 真实宿主弹窗与账单

## 7. 业务落地映射（强制 · 与构成深度表正交）

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A  

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|------------|
| BL1 | 缺证据不得宣称全过 | 分母锁定 + overall 合取 | V-R1-1 / S1 |
| BL2 | 库测≠正式 CLI | entry 错配 → not_evaluated | V-R2-1 / S2 |
| BL3 | 边界拒绝须可识别冲突 | conflict_code 判别 | V-R2-2 / S3 |
| BL4 | 连续路径不可拼接碎片 | chain.complete 同 id | V-R2-3 / S4 |
| BL5 | 只派缺项且可影响面重验 | dispatch_gaps + fingerprints | V-R4-1 / S5 |
| BL6 | 公共入口给出逐项结论 | accept-coverage / done opt-in | V-R3-1 / S7 |

## 8. 必填澄清维度（Phase 0）

| 维度 | 结论 / 处置 | 证据落点 |
|------|-------------|----------|
| 业务解释歧义 | 已扫描；Q1 关闭 opt-in | clarify §2′ / Q1 |
| 意图理解 | 已填 | clarify §0″ / requirement-trace |
