# Design: workflow-final-hardening-and-acceptance

## 0′. 扫读摘要

| 字段 | 内容（≤2 行） |
|------|---------------|
| 方案一句话 | 在现有脚本/模块上做 fail-closed 修复，用主入口接线 + 正反样本证明能力真正生效 |
| 关键取舍 | 默认强制（新 change）与历史兼容（legacy profile）分离；估算成本显式标记 |
| 最大风险 | 收紧默认影响历史 change；以显式 legacy 来源与迁移策略缓解 |

## 0. 填写顺序（AI 填 / 人工逐步确认）

S1 架构总览 → S2 驱动/QAS → S3 候选 → S4 Seam → S5 ADR/契约；本文已按序填写。

## 1. Architecture Overview

```
/sdd → flow_gate.start/phase ──► capability policy (mandatory → project → change)
                                   ├─ requirement gate (fail-closed)
                                   ├─ codebase-aware gate (fail-closed)
                                   └─ decision gate (enforced for current profile)
workflow_run.execute ──► price → reserve → worker → usage → commit(keyset) → verify
workflow_ctl verify ──► run.json + audit.jsonl + evidence.json + cost-ledger.json
code_assets.verify_applied ──► strip comments/strings → symbol evidence
decision/* ──► bind nonce + hashes; replay/cross-run reject
context_governance.strategy_for ──► mandatory isolation first
```

## 2. Architecture Drivers / Quality Attribute Scenarios

| # | 刺激 | 响应 | 度量 | 机制 | fitness check |
|---|------|------|------|------|---------------|
| QAS-1 | 空 run-dir 调 verify | 返回 FAIL | 退出码 1 且 problems 非空 | 必需文件+哈希+链校验 | `python3 -m pytest tests/test_workflow_runtime.py -k verify` |
| QAS-2 | 金额超预算 | 拒绝后续调用并 verify FAIL | remaining_cost<0 ⇒ FAIL | 价格表+reserve/commit+cost 校验 | `python3 -m pytest tests/test_workflow_runtime.py -k cost` |
| QAS-3 | 删除强制能力配置 | 仍执行门禁 | 缺配置 ⇒ 按当前 profile 强制 | capability policy fail-closed | `python3 scripts/verify.py guard --strict` |
| QAS-4 | 注释中出现组件名 | 复用校验 FAIL | ok=false | 去注释/字符串+符号证据 | `python3 -m pytest tests/test_code_assets.py -k comment` |
| QAS-5 | 伪造 executed=true | NEW 决策被拒 | 缺 query 字段 ⇒ 拒绝 | 查询证据模式校验 | `python3 -m pytest tests/test_code_assets.py -k search` |
| QAS-6 | phase4 显式 ARTIFACT_ONLY | 仍强制 FRESH_CONTEXT | strategy==FRESH_CONTEXT | 优先级重排 | `python3 -m pytest tests/test_context_governance.py -k mandatory` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 现有模块内 fail-closed 修复 + 主入口接线 | 不推倒重来 | 可逐项回归、保留契约 | 历史兼容需显式登记 | 高 | 采纳 | 现有模块无法承载幂等/锁 |
| B 独立硬化服务统一接管 | 集中治理 | 概念统一 | 重复实现、违反不重复建设 | 中 | 否决 | 现有模块无法闭环 |
| C 仅改提示词/文档 | 成本低 | 快 | 违反源码修复要求 | 高 | 否决 | 不适用 |

## 3′. 机制如何支撑（业务落地支撑）

| 业务结果 | 机制 |
|----------|------|
| 空证据不可过审计 | run 元数据 + 必需文件 + 哈希链 + 证据索引校验 |
| 预算不可突破 | 价格表 + reserve/commit + cost budget verify |
| 门禁不可关 | capability policy（缺配置=强制） |
| 复用必须真实 | 注释/字符串剥离 + 符号证据 |
| 审批不可伪造 | nonce 单次 + 多哈希绑定 + trust 分级 |
| 隔离不可覆盖 | 强制隔离优先级 |

## 4. Seams

| Seam | 变化 | 风险 |
|------|------|------|
| verify CLI 语义 | 增加 status/退出码 2 | 调用方需按新语义 |
| change 配置 | 新增 capability_profile | 历史 change 需 legacy 标识 |
| 账本条目 | 新增 cost_source/estimate/keyset | 旧账本兼容读取 |
| strategy_for | 强制隔离优先 | 显式弱化策略被拒 |

## 5. Decision Records

| ID | 决策 | 理由 |
|----|------|------|
| D1 | 缺失配置按强制能力处理 | 防「删字段即关闭」 |
| D2 | 历史兼容必须带 legacy 来源 | 可审计、防冒充 |
| D3 | 成本缺价格时拒绝（有 cost budget）或标 estimate | 不伪造真实费用 |
| D4 | 复用校验以符号证据为准 | 注释/字符串不是复用 |
| D5 | 强制隔离拒绝显式弱化 | 防评审污染 |
| D6 | verify 五态 | 区分未开始/运行中/失败/不完整/通过 |

## 6. Failure Modes and Blast Radius

| 失败模式 | 影响 | 缓解 |
|----------|------|------|
| verify 误判运行中为通过 | 交付语义错误 | 五态 + 退出码 2 |
| 价格缺失导致无法估算 | 无法执行有成本预算任务 | 显式 `--max-cost-per-call` 或拒绝 |
| legacy 兼容被滥用 | 门禁被绕过 | legacy 需来源+迁移+审计 |
| 符号分析误判动态调用 | 复用误杀/误放 | 低置信降级人工评审 |

## 7. API / Contract Changes

- `workflow_ctl verify`：新增 `status` ∈ {NOT_STARTED, RUNNING, FAILED, INCOMPLETE, VERIFIED}；退出码 0=VERIFIED，1=FAILED/INCOMPLETE/NOT_STARTED，2=RUNNING。
- `CostLedger.commit(key, tokens, cost, usage)`：同 key 幂等；条目含 `cost_source`/`estimate`。
- `strategy_for`：强制隔离时显式弱化策略 → Rejected。
- `verify_applied`：返回新增 `evidence`/`confidence`，`ok` 仅由符号证据决定。

## 8. Data Model Changes

- `run.json`：run_id/change/phase/status/started_at/finished_at/zero_model_calls。
- `cost-ledger.json`：`committed_keys`、entries[].cost_source/estimate、`zero_calls`。
- `evidence.json`：entries[].kind/link/sha256（已有，增加必需 kind 校验）。

## 9. Migration Strategy

- 旧账本：缺 `committed_keys` 时按 entries key 重建；缺 cost_source 的条目视为 `legacy` 并在 verify 中记 note（不误判篡改）。
- 旧 change：无 `capability_profile` 且无 legacy 来源 ⇒ 视为当前 profile（强制）；仅在显式登记 `legacy_source` 时降级。

## 10. Walking Skeleton / Viability Spike (W0)

- W0：`workflow_ctl verify` 对空目录 FAIL、对最小合法 run PASS；`flow_gate.phase` 在缺字段时仍执行门禁。以定向 pytest 证明。

## 11. Evolution / Revisit Triggers

- 若出现跨机审批/真实供应商账单 API，重新评估审批与成本模型。

## 12. Landing Order

T01 成本 → T02 审计 → T03 能力策略 → T06 需求门禁 → T04 复用 → T05 查询 → T07 审批 → T08 隔离 → T09–T12 接线/恢复/E2E → T13 回归。

## 13. 质量属性覆盖自查

| 质量属性 | 覆盖 |
|----------|------|
| 可审计 | QAS-1/2 |
| 安全 | QAS-5/6 |
| 可复跑 | 全部以 pytest/verify.py 复跑 |

## 14. 主路径逻辑流（逐步）

1. /sdd 启动 → flow_gate.start 读取 route，能力策略解析；2. Phase0 产出意图卡/访谈；3. G0 校验需求基线；4. Phase1 设计+复用分析；5. G2；6. Phase3 实现（dispatch→task-done）；7. G3；8. Phase4 独立审查；9. G5 归档；10. verify 最终验收。
