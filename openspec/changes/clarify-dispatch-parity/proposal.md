# Proposal: clarify-dispatch-parity

**Change**: `clarify-dispatch-parity`
**范围权威**: Phase 0 对齐结果 + 本提案
**前置**: 无

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | `/sdd` 澄清→派发路径与 decision-consistency / slim 组包 / 票验收语义不一致，导致假绿与漏检 |
| 交付 | 决策边界一致性（含集合）、单票验收范围、PASS 标记覆写、正式入口成功链与可复跑证据 |
| 不做 | 自动识别遗漏验收标准（另开 change）；真实宿主弹窗与账单 |
| 人读 brief | `human-brief.md`（必产；与 design 同轮） |

## 1. Problem Statement

工作流已有 DecisionStore 与 `verify.py decision-consistency`，但集合约束可被空 `boundary` 绕过；单票验收扫全 change；失败后旧 PASS 标记可残留；验收脚本可用后续 `load_rules`/`assemble` 掩盖正式 `flow_gate phase` 失败。需要在不削弱既有门禁的前提下把公共入口成功链与判据收口。

## 2. Proposed Solution

- 集合边界：缺字段 / 空集 / 漂移分判；票契约选择性继承多维决定
- 单票 scoped 扫描；change 级总检仍全量
- `ticket-accept` / `task-done` 每次覆写标记，FAIL 使旧 PASS 失效
- 正式入口链：NEEDS_DECISION → 夹具回答/审批 → 补齐基线/画像/复用/索引 → Phase 3 `flow_gate phase --action implement` rc=0 → assemble 送达 → 同票验收
- 验收脚本：等待审批分支允许 NEEDS_DECISION；成功派发分支必须断言正式入口 rc=0

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 扩展既有 consistency + flow_gate | 最小改动、复用 DecisionStore | 与现门禁同构 | 夹具需补齐 codebase-aware 前置 | 高 | 采纳 | 门禁语义变更时重评 |
| B 新建第二套状态存储 | 隔离清晰 | 与台账双源冲突 | 低 | 否决：禁止第二状态源 | 规则层授权另建时 |
| C 关闭 codebase-aware 门禁跑通链 | 夹具更简单 | 削弱强制能力 | 中 | 否决：不得为假绿降门禁 | 永不 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | `scripts/wf/decision/consistency.py`、`flow_gate.py`、验收脚本与专项测试 |
| 上游 / 下游 | `/sdd` → `flow_gate --profile slim`；`verify.py decision-consistency` |
| 数据 / 契约 | 票产物 `ticket_id` + boundary；`.flow/ticket-accept-*.json` 状态覆写 |
| 运维 / 部署 | `install-agent-runtime.sh` 同步 Cursor/ZCode 副本 |
| 风险 | 夹具用 terminal trust，非原生弹窗；须在证据中标注 |

## 5. Source Items

- `X1`：集合约束仅凭 decision_id 可通过
- `X2`：单票验收扫描过大
- `X3`：旧 PASS 标记
- `X4`：正式入口成功链与成功判据
- `X5`：本 change 交付物（proposal/tasks/VM/DoD）
- `X6`：自动识别遗漏验收标准（显式范围外）

### 5.1 范围表（含 REQ ID）

| 源条目 | REQ ID | 内容 | 三态 | 落点/依据 |
|--------|--------|------|------|-----------|
| X1 | REQ-1 | 集合边界分判与选择性继承 | 本次纳入 | 本 change 交付 |
| X2 | REQ-2 | 单票 scoped 验收 | 本次纳入 | 本 change 交付 |
| X3 | REQ-3 | PASS 标记覆写 | 本次纳入 | 本 change 交付 |
| X4 | REQ-4 | 正式入口成功链 + 判据 | 本次纳入 | 本 change 交付 |
| X5 | REQ-5 | proposal/tasks/VM/DoD | 本次纳入 | 本 change 交付 |
| X6 | — | 自动识别遗漏验收标准 | 显式范围外 | 另开 change |

## 6. Explicit Non-Goals

- 自动识别遗漏验收标准
- 真实 Cursor/ZCode 原生弹窗与宿主用量账单
- 放宽 codebase-aware / requirement_hardening 强制能力

## 7. 需求对抗清单（Phase 0 出口 · 随提案携带）

| # | 维度 | 问题 | 处置（改需求 / 接受假设 / 入 Non-Goals） |
|---|------|------|------------------------------------------|
| 1 | 隐含假设 | 夹具 terminal 是否可代替弹窗 | 入 Non-Goals：证据标注未验证原生弹窗 |
| 2 | 边界条件 | 多维决定是否强制全量复制 | 改需求：票契约选择性继承 |
| 3 | 验收可测 | 正式派发成功以何为准 | 改需求：`flow_gate phase` rc=0，禁止 load_rules 掩盖 |
| 4 | 歧义表述 | 「派发」含 task-graph dispatch 否 | 接受假设：串行票以 phase+action 为正式入口；task-done 另径 |
| 5 | NFR | 同步运行时副本是否阻断 | 接受假设：revision 未变则只 rsync 脚本副本 |
