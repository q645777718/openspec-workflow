# Design: expert-context-governance

## 0. 设计会话（S1–S5）

- S1 目标：跨专家只传必要产物；评审全新；同专家可恢复。
- S2 约束：复用现有 context-manifest/rules_pack/workpad/task-graph/Cline Runtime；不改上游技能正文。
- S3 备选：扩展 `wf/context.py` vs 新模块；JSON vs YAML 策略；session 存 workpad vs run 目录。
- S4 决策：新模块 + 复用既有函数；JSON 策略（零依赖）；session 存 run 目录；控制器 + worker 双重强制。
- S5 验证：单元/集成/真实多 Agent E2E；G2/G3/G4。

## 候选方案与取舍

| 候选 | 做法 | 取舍 |
|---|---|---|
| A | 沿用现状：扩展 `wf/context.py` | 单文件，隔离/预算/权限混杂，难测 |
| B | 最小扩展：新模块 `wf/context_governance.py` 复用 helper | 职责单一、可测、不重复；选中 |
| C | 外置服务 | 过重，违背“不引入非必要服务”；否决 |

可逆性：B 可回退为 A；改选触发：需要跨进程/跨机器强制执行时重开。

DEEPENING：N/A + 理由：本 change 不改变目标业务模块的深模块接口/Seam，只改控制面上下文治理；
若未来接入业务仓跨模块调用图，必须补 DEEPENING/CodeGraph 证据。

## 质量属性 / QAS

| 刺激 | 响应 | 度量 | 机制 | fitness check |
|---|---|---|---|---|
| 评审请求上下文 | 只给 specs/design/acceptance/diff/evidence | 0 私有标记 | FRESH 过滤 + 污染扫描 | test_fresh/contamination + E2E |
| 下游实现请求 | 给 decisions/basis/constraints/acceptance | 100% 七字段 | handoff 完整性与拒绝 | test_artifact_only/missing |
| 同专家重试 | 恢复自身 session | 五项全匹配 | SessionStore.validate | test_session/E2E |
| 超预算 | 保留必填、丢可选 | handoff 不丢 | 预算裁剪/拒绝 | test_budget |

## Seam

- Governor 是唯一上下文装配入口；worker 只执行策略结果。
- handoff.context 是跨专家结构化通道；session 是私有通道，二者不相交。
- FRESH_CONTEXT 在 Governor 层就拒绝 handoff/session，不依赖提示词。

## 关键决策

| ID | 决策 | 依据 |
|---|---|---|
| D1 | 四策略，默认 ARTIFACT_ONLY，Phase 2/4 与评审角色 FRESH_CONTEXT | 用户要求 + 评审独立性 |
| D2 | handoff.context 必填 7 字段，缺失即拒绝 | 防止决策/约束丢失 |
| D3 | Session 只允许同 task/owner 恢复，校验 5 项 | 防错配/重放 |
| D4 | 权限白/黑名单在 Governor 强制执行 | 不能只靠提示词 |
| D5 | provenance 写入候选，session 内容不写入 | 可追溯且防泄漏 |
| D6 | 策略 JSON 而非 YAML | 避免运行时 YAML 依赖；YAML 保留阶段清单 |

## 结构影响面（CodeGraph）

N/A：本 change 只改控制面脚本/模板/协议，不触及目标业务仓的 Seam/公共接口；无需对目标仓建索引。
触发条件：若未来把 Governor 接入目标业务仓的跨模块调用图，必须补 CodeGraph 证据。

## W0 走通骨架

已走通：治理单元测试 → 控制器集成（ARTIFACT_ONLY/FRESH/SESSION_RESUME）→ 真实 Docker worker +
真实模型多 Agent E2E（context_governance_e2e PASS）。证据：`evidence/context-e2e-summary.json`。

## 业务落地支撑（机制如何支撑业务结果）

| 业务结果 | 机制 | 验收映射 |
|---|---|---|
| 下游获得必要决策 | handoff.context + ARTIFACT_ONLY | V1-R2-1 / AS-CTX-2 |
| 评审独立 | FRESH_CONTEXT 拒绝 handoff/session | V1-R4-1 / AS-CTX-7 |
| 同专家可恢复 | SessionStore 五项校验 | V1-R5-1 / AS-CTX-3 |
| 不泄漏/可追溯 | 污染/越权检测 + provenance | V1-R8-1 / V1-R7-1 |

## 落地顺序

1. 策略/完整性/权限/预算/污染（T01）。
2. worker 协议与 session restore（T02）。
3. 控制器集成、真实多 Agent E2E、文档/五项闭环（T03）。
