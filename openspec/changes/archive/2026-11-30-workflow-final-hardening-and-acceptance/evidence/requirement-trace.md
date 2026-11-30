# Requirement Trace: workflow-final-hardening-and-acceptance

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|---|---|---|---|---|
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH01 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH02 | mapped | clarify.md §0″ |
| INT-2 | 只收敛修复，不扩充架构 | REQ-FH03 | mapped | clarify.md §0′ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH04 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH05 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH06 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH07 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH08 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH09 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH10 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH11 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH12 | mapped | clarify.md §0″ |
| INT-1 | 已存在能力在正常 /sdd 中真正生效 | REQ-FH13 | mapped | clarify.md §0″ |
| INT-1 | 保留冻结契约 | REQ-A | mapped | acceptance-matrix.md |
| INT-1 | 保留冻结契约 | REQ-CB | mapped | acceptance-matrix.md |
| INT-1 | 保留冻结契约 | REQ-RA | mapped | acceptance-matrix.md |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|---|---|---|---|---|---|
| REQ-FH01 | design.md §3 候选A / §6 D1 / selection-matrix.md | T01 | AS-FH01-1/2/5 | evidence/cost-governance-results.json | mapped |
| REQ-FH02 | design.md §6 D6 / §7 verify / selection-matrix.md | T02 | AS-FH02-1, AS-FH02-2, AS-FH02-4 | evidence/negative-test-results.json | mapped |
| REQ-FH03 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T03 | AS-FH03-1, AS-FH03-2, AS-FH03-3 | evidence/mandatory-gate-results.json | mapped |
| REQ-FH04 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T04 | AS-FH04-1 | evidence/reuse-verification-results.json | mapped |
| REQ-FH05 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T05 | AS-FH05-1, AS-FH05-2 | evidence/reuse-verification-results.json | mapped |
| REQ-FH06 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T06 | AS-FH06-1 | evidence/mandatory-gate-results.json | mapped |
| REQ-FH07 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T07 | AS-FH07-1, AS-FH07-2, AS-FH07-3 | evidence/host-interaction-results.json | mapped |
| REQ-FH08 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T08 | AS-FH08-1 | evidence/context-isolation-results.json | mapped |
| REQ-FH09 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T09 | AS-FH09-1 | evidence/requirement-interview-e2e.json（缺真实用户→NOT_EVALUATED） | mapped |
| REQ-FH10 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T10 | AS-FH10-1 | evidence/test-results.md | mapped |
| REQ-FH11 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T11 | AS-FH11-1 | evidence/host-interaction-results.json | mapped |
| REQ-FH12 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T12 | AS-FH12-1/2 | evidence/fault-recovery-results.json | mapped |
| REQ-FH13 | design.md §6 D1-D6 / §12 落地顺序 / selection-matrix.md | T13 | AS-FH13-1 | evidence/regression-results.json | mapped |
| REQ-A | proposal.md#frozen | T13 | 矩阵 | acceptance-matrix.md#A | mapped |
| REQ-CB | proposal.md#frozen | T13 | 矩阵 | acceptance-matrix.md#CB | mapped |
| REQ-RA | proposal.md#frozen | T13 | 矩阵 | acceptance-matrix.md#RA | mapped |
