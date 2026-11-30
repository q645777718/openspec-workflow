# Proposal: expert-context-governance

## 源材料与范围闭包

本 change 的源材料 = 用户 2026-11-30 的 10 条要求 + 交接包 01–04 的 Cline Runtime 契约 +
现有 `context-manifest.yaml` / `rules_pack` / `workpad` / `task-graph` / Cline Runtime 实现。

| 源条目 | 内容 | 覆盖 |
|---|---|---|
| S1 | 四策略 ARTIFACT_ONLY / SESSION_RESUME / SELECTIVE_CONTEXT / FRESH_CONTEXT | REQ-1 |
| S2 | 跨专家只传结构化产物/决策/依据/约束/依赖/验收 | REQ-2 |
| S3 | 上游产物信息完整性，防止调研/权衡/风险/业务约束丢失 | REQ-3 |
| S4 | Phase 2/4 与独立任务评审必须全新上下文 | REQ-4 |
| S5 | 同专家重试/恢复可继承自身 Session，但校验身份/版本/输入哈希/门禁 | REQ-5 |
| S6 | 按角色/阶段/依赖/权限/预算动态组装 | REQ-6 |
| S7 | 记录来源/版本/哈希/策略/父子任务/Session/Token | REQ-7 |
| S8 | 完整性、污染、越权检测，不能只靠提示词 | REQ-8 |
| S9 | 真实多 Agent 正反向测试 | REQ-9 |
| S10 | 五项闭环验收标准 | REQ-10 |

## 问题

现有 `context-manifest.yaml` 只声明阶段读写，未被 assembler 读取；`wf/context.py` 无策略、无
Session、无完整性/污染/越权检测、无 provenance；`handoff` 只有 artifact/open_items/blockers，
决策依据与约束在交接时可能丢失；worker 协议不区分上下文策略。

## 范围内

- 四种策略与策略选择规则；结构化 handoff 契约；完整性校验。
- Phase 2/4/独立评审 FRESH_CONTEXT 强制隔离。
- 同专家 SESSION_RESUME（含身份/版本/输入哈希/门禁哈希校验）。
- 动态 Context Assembler、Token 预算、provenance。
- 污染/越权检测（控制器 + worker + session store）。
- 单元/集成/真实多 Agent 正反向 E2E；五项闭环文档。

## 范围外

- 跨机器/跨宿主 Session 迁移。
- 人类评审会话的替代（A03/A12 仍由人类/独立会话承担）。
- 修改上游 skills 正文。
- IoT 真实业务（无环境）。

## 影响

控制面 `scripts/wf/`、`workflow_run`/`workflow_ctl`、worker 协议、task-graph schema、
`templates/context-manifest.yaml`、文档与测试。workpad 仍是唯一状态源。
