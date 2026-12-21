# 需求拆解文档: hitl-hard-gate

**需求源模式**: B（会话归档：本 change `issue.md` 的「需求来源」节，引用用户原话）
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/adr/` + 本 change 的 `design.md` / `specs/hitl/spec.md`

> Phase 0 出口强制产物。缺本文件（或等价成文拆解）不得进入 Phase 1。

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 缺决策推不动 | 未初始化或缺必需类型 ⇒ `osw state advance` 拒绝 | P0 |
| BP2 | 缺决策发不了版 | 发布前 L3 决策必须获批，且判定在任何写入之前 | P0 |
| BP3 | 门禁不再 advisory | `verify.py decision` 判 FAIL；归档 change 豁免 | P0 |
| BP4 | 新 change 默认已配置 | `osw new` 自动写决策门禁配置 | P1 |
| BP5 | 防篡改 | 决策记录被改或损坏即阻断 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标响应） | 失败策略 |
|----|--------------------|------------------|----------|
| IX1 | change 未初始化决策门禁 | 视为缺该阶段全部必需类型，拒绝推进并给补救命令 | fail closed，不静默放行 |
| IX2 | `--force` 推进 | 仍过决策门禁 | 只跳阶段序，不跳决策 |
| IX3 | 发布前 | 在任何写入之前判定决策门禁 | 被拒不留 MANIFEST.json |
| IX4 | 归档 change | 不追溯现行决策门禁 | 冻结历史由基线哈希守护 |
| IX5 | 决策记录被篡改 | 判损坏并阻断，不冒充已获批 | 无法证明曾获批即拒绝 |

无跨能力联动：不勾选（本 change 涉及状态机、发布、验收三条执法路径）。

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| `require_decisions_ok(change, phase)` | `osw_state` | `osw` 命令入口 | 单一判定点，不各自实现 |
| `DecisionGate.evaluate(phase=...)` | `wf.decision` | `require_decisions_ok` / `verify` | 纯查询，不在查询层阻断 |
| `verify.py decision` | `verify` | CI / 人 | 由 advisory 升 FAIL |

## 4. 业务约束

- 未初始化 MUST 阻断（用户明确要求）。
- `--force` MUST NOT 跳过决策门禁。
- 门禁判定 MUST 在发布写入之前。
- 归档 change MUST 豁免。

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 既有活动 change 立刻变红 | 迁移中断 | 有意的破坏性变更；每个 change 需 init + 真实裁决 |
| 阶段键不匹配（`S0` vs `0`）导致静默失效 | 门禁形同虚设 | 归一化 + 回归 `unconfigured_blocks` |
| `--force` 成为万能钥匙 | 门禁被绕过 | `--force` 只跳阶段序 |
| 被拒时留下半成品产物 | 状态污染 | 判定前置到写入之前 |

## 6. Non-Goals（可选）

- 不代用户记录「已批准」。
- 不实现宿主弹窗。
- 不改 `flow_gate` 既有行为。

## 7. 业务落地映射（强制 · 与构成深度表正交）

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A
- **理由**：不适用——引入新的可执行行为与阻断语义
- **触发条件**：—

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|-------------|
| BP1 | 缺决策推不动 | `advance` 入口前置 `require_decisions_ok` | D2 / D3 / V-R2-1 |
| BP2 | 缺决策发不了版 | `ship` 首行判定，先于 MANIFEST 写入 | D5 / V-R3-1 |
| BP3 | 门禁不再 advisory | `decision` 移出 advisory 集合 | D7 / D8 / V-R4-1 |
| BP4 | 新 change 默认已配置 | `osw new` 自动 `write_config` | D9 / V-R5-1 |
| BP5 | 防篡改 | `StoreCorrupt` 转干净 `StateError` | D10 / V-R6-1 |

## 8. 追溯

需求 ↔ 规格 ↔ 验收：见 `plan.md` 的 DoD 表与 `specs/hitl/spec.md` 的 Validation Matrix。
