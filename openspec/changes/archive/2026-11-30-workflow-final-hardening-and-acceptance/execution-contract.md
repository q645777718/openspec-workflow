# Execution Contract: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**Status**: designed
**Owner**: `engineering-backend-architect`
**输入**: proposal.md、design.md、`specs/workflow-final-hardening-and-acceptance/spec.md`、acceptance-samples.md（双输入：无 AS 不得开实现票）
**范围权威**: Phase 0 对齐记录（clarify.md）
**Blocked by（change 级）**: 无
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief
**角色锁**：Phase 3 禁止静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行 / 并行约束：本流水线不允许并行派发；按 blocking edges 逐张推进。
- 垂直切片：每张票贯穿所需层，可独立 verify。
- W0：`workflow_ctl verify` 空目录 FAIL / 最小合法 run PASS（见 T02）。

## W0 — Walking Skeleton

- **Title**: verify 最小闭环
- **What it delivers**: run.json + audit/evidence/ledger 存在性与校验 → 空目录 FAIL、合法 run PASS。
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L3
- **落地文件集**: `scripts/workflow_ctl.py`, `scripts/wf/audit.py`, `tests/test_workflow_runtime.py`
- **AS refs**: AS-FH02-1, AS-FH02-2
- **Acceptance criteria**:
  - [ ] 空 run-dir 退出 1，status=NOT_STARTED
  - [ ] 最小合法 run 退出 0，status=VERIFIED

## 实现票

### T01 成本治理
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**: `scripts/wf/audit.py`, `scripts/workflow_run.py`, `scripts/wf/pricing.py`
- **AS refs**: AS-FH01-1, AS-FH01-2, AS-FH01-3
- **Acceptance criteria**: 预算 1 实际 2 FAIL；并发不超限；缺价格 estimate 或拒绝；重复 usage 只记一次。

### T02 审计证据完整性
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L3
- **落地文件集**: `scripts/workflow_ctl.py`, `scripts/wf/audit.py`, `scripts/workflow_run.py`
- **AS refs**: AS-FH02-1, AS-FH02-2
- **Acceptance criteria**: 五态；缺失/空/篡改/跨 run 全部拒绝。

### T03 默认能力策略
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**: `scripts/wf/capabilities.py`, `scripts/flow_gate.py`, `scripts/new_change.py`
- **AS refs**: AS-FH03-1
- **Acceptance criteria**: 缺字段仍强制；legacy 需来源+迁移。

### T04 复用真实性
- **Blocked by**: T03
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**: `scripts/wf/code_assets.py`
- **AS refs**: AS-FH04-1, AS-FH04-2
- **Acceptance criteria**: 注释/字符串/import-only 拒绝；调用/注入/继承通过。

### T05 查询证据
- **Blocked by**: T04
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**: `scripts/wf/code_assets.py`
- **AS refs**: AS-FH05-1
- **Acceptance criteria**: 完整记录通过；仅 executed / 伪造 / 跨项目拒绝。

### T06 需求门禁防绕过
- **Blocked by**: T03
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**: `scripts/flow_gate.py`, `scripts/wf/capabilities.py`
- **AS refs**: AS-FH06-1
- **Acceptance criteria**: 删配置/直跳/resume 均被拒。

### T07 审批边界
- **Blocked by**: T06
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**: `scripts/wf/decision/*`
- **AS refs**: AS-FH07-1
- **Acceptance criteria**: 伪造/重放/跨 run 拒绝；剩余风险登记。

### T08 上下文隔离
- **Blocked by**: T07
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**: `scripts/wf/context_governance.py`
- **AS refs**: AS-FH08-1
- **Acceptance criteria**: 强制隔离优先；合法策略仍生效。

### T09–T13 接线/恢复/回归
- **Blocked by**: T08
- **Status**: ready-for-agent
- **执行者**: testing-integration
- **attempt**: 0
- **DoD 层**: L3
- **落地文件集**: `tests/`, `openspec/changes/workflow-final-hardening-and-acceptance/evidence/`
- **AS refs**: AS-FH09-1, AS-FH10-1, AS-FH11-1, AS-FH12-1
- **Acceptance criteria**: 真实环境缺失项 NOT_EVALUATED；回归可复跑。
