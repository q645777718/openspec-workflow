# Proposal: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**范围权威**: Phase 0 对齐记录（clarify.md §0″/§1′）+ 用户《最终工程收敛、缺陷修复及独立验收指令》
**前置**: 已完成 `unified-human-decision-orchestration` / `codebase-aware-workflow-orchestration` / `requirement-alignment-hardening` 的主体建设

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | 已存在的能力未默认进入主流程，且空证据/超预算/伪造复用/配置关闭门禁可被放过 |
| 交付 | 7 个已确认缺陷的源码修复 + 默认能力策略 + 真实证据复核 + 回归与独立验收矩阵 |
| 不做 | 不新增架构/专家，不重复实现已有模块，不用提示词或删测试换 PASS |
| 人读 brief | `human-brief.md`（必产；与 design 同轮） |

## 1. Problem Statement

独立反向测试确认：`workflow_ctl verify` 对不存在/空运行目录返回 `verified=true`（P0）；金额预算固定以 `0.0` 记账且 `CostLedger.verify` 不检查金额（P1）；`flow_gate` 的 `codebase_aware` / `requirement_hardening` 依赖 change 配置字段，删除即关闭（P0/P1）；`verify_applied` 以全文字符串命中判断复用，注释/字符串也算（P1）；NEW 决策只检查 `executed=true`（P1）；显式 `ARTIFACT_ONLY` 可覆盖 Phase 4 强制 `FRESH_CONTEXT`（P1）；审批证据 `identity_verified=false` 且未绑定重放防护（P1）。这些缺陷让"已存在能力"在真实主流程中不生效，整体发布验收不能通过。

## 2. Proposed Solution

按优先级以「最小源码修复 + 主入口接线 + 正反样本」闭环：

1. **审计证据完整性（P0）**：`workflow_ctl verify` 增加运行元数据与必需文件/内容/哈希/链校验，区分 NOT_STARTED / RUNNING / FAILED / INCOMPLETE / VERIFIED；空证据一律 FAIL。
2. **默认能力策略（P0）**：新增统一能力生效规则（冻结约束 → 强制能力 → 项目策略 → change 适用性 → 任务配置）；新 change 默认写入强制能力；缺失配置不得解释为关闭；历史兼容须带来源与迁移策略。
3. **需求门禁防绕过（P1）**：需求门禁按能力策略 fail-closed；主入口（/sdd、run、resume、worker）统一拒绝绕过。
4. **成本治理（P1）**：价格表 + 保守上限估算；reserve/commit 用真实或显式估算成本；幂等键防重复计费；`verify` 同时校验 token 与金额。
5. **复用真实性（P1）**：去注释/字符串后按语言符号关系校验（调用/引用/实现/注入/继承/组合）；动态机制降级低置信 + 人工评审。
6. **查询证据（P1）**：由执行层记录 query_id/target/fingerprint/tool/result hash；NEW 决策校验真实查询与必要性。
7. **审批边界（P1）**：响应绑定 decision/run/change/task/input_hash/gate_hash + 单次 nonce；伪造/重放/跨 run 复用拒绝；剩余风险如实登记。
8. **上下文隔离（P1）**：强制隔离优先级高于显式参数；保留四种策略。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 在现有脚本上做最小修复 + 主入口接线 | 不推倒重来、保留冻结契约 | 改动可控、可逐项回归 | 需仔细处理历史兼容 | 高 | 采纳 | 出现无法在现有结构内闭环的入口 |
| B 新建独立「硬化层」服务统一接管审计/成本/复用 | 集中治理 | 概念统一 | 重复实现已有模块，违反不重复建设 | 中 | 否决 | 若现有模块无法承载幂等/锁语义 |
| C 仅改提示词/文档要求 Agent 遵守 | 成本最低 | 快 | 违反「不得以提示词代替源码修复」 | 高 | 否决 | 不适用 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | `scripts/workflow_ctl.py`、`scripts/workflow_run.py`、`scripts/wf/audit.py`、`scripts/wf/code_assets.py`、`scripts/wf/requirements.py`、`scripts/flow_gate.py`、`scripts/wf/context_governance.py`、`scripts/wf/decision/*` |
| 上游 / 下游 | /sdd 入口、new_change、targetctl、Cline runtime、CodeGraph 生命周期 |
| 数据 / 契约 | run 元数据与账本字段扩展；verify JSON 增加 status；旧账本兼容读取 |
| 运维 / 部署 | 不新增服务；价格表为仓库配置（带 source/version） |
| 风险 | 收紧默认（fail-closed）可能影响历史 change；以显式 legacy 兼容+迁移策略缓解 |

## 5. Source Items

- `X1`：空审计证据错误通过（BUG-02，P0）
- `X2`：新增工程能力未默认强制接入（BUG-03，P0）
- `X3`：需求对齐门禁可关闭（BUG-06，P1）
- `X4`：金额成本治理不完整（BUG-01，P1）
- `X5`：复用真实性校验漏洞（BUG-04，P1）
- `X6`：复用查询证据可伪造（BUG-05，P1）
- `X7`：人工决策可信边界不足（BUG-07，P1）
- `X8`：FRESH_CONTEXT 策略可被显式覆盖（风险）
- `X9`：主动需求访谈 / CodeGraph 全阶段消费 / 全宿主接线 / 故障恢复 / E2E / 回归 / 独立验收

### 5.1 范围表（含 REQ ID）

| 源条目 | REQ ID | 内容 | 三态 | 落点/依据 |
|--------|--------|------|------|-----------|
| X1 | REQ-FH02 | 审计证据存在性/完整性/一致性 | 本次纳入 | 本 change 交付 |
| X2 | REQ-FH03 | 默认强制能力与主入口接线 | 本次纳入 | 本 change 交付 |
| X3 | REQ-FH06 | 需求门禁防绕过 | 本次纳入 | 本 change 交付 |
| X4 | REQ-FH01 | 金额与 Token 预算完整治理 | 本次纳入 | 本 change 交付 |
| X5 | REQ-FH04 | 代码真实复用校验 | 本次纳入 | 本 change 交付 |
| X6 | REQ-FH05 | 真实查询及新增必要性证据 | 本次纳入 | 本 change 交付 |
| X7 | REQ-FH07 | 可信审批及防伪造 | 本次纳入 | 本 change 交付 |
| X8 | REQ-FH08 | 强制独立评审隔离 | 本次纳入 | 本 change 交付 |
| X9 | REQ-FH09..FH13 | 访谈/CodeGraph/宿主/恢复/E2E/回归/独立验收 | 本次纳入（缺环境项 NOT_EVALUATED） | 本 change 交付 |
| — | REQ-A / REQ-CB / REQ-RA | 原冻结契约复核 | 本次纳入（复核，不改历史证据） | acceptance-matrix.md |

## 6. Explicit Non-Goals

- 不新增专家/技能数量，不新建并行状态源。
- 不把 NOT_EVALUATED 转 PASS，不用 Mock 冒充真实宿主/模型/业务。
- 不删除测试、不弱化断言、不跳过失败样本。

## 7. 需求对抗清单（Phase 0 出口 · 随提案携带）

| # | 维度 | 问题 | 处置（改需求 / 接受假设 / 入 Non-Goals） |
|---|------|------|------------------------------------------|
| 1 | 隐含假设 | 「保守上限估算」是否算真实账单？ | 接受 A-1：estimate 标记，缺价格不伪造 |
| 2 | 边界条件 | 零模型调用任务如何证明零成本？ | 改需求：账本必须存在并声明 zero_calls |
| 3 | 验收可测 | 注释字符串样本能否被判 FAIL？ | 改需求：去注释/字符串后按符号证据 |
| 4 | 歧义表述 | clarify §2′ 5 类 5 行 → A-1..A-6 | 接受假设 |
| 5 | NFR（性能/安全/…） | 同机同权限伪造是否可完全防？ | 接受 A-5：绑定+防重放+剩余风险登记 |
