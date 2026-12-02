# Requirement Trace: approval-gate-bootstrap

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|---|---|---|---|---|
| INT-1 | 首次启动自动探测并确认审批通道 | REQ-1/2/3 | mapped | clarify.md §0″ |
| INT-2 | 身份确认与 reviewer≠runner | REQ-4 | mapped | identity_verifier |
| INT-3 | 后续 gate 复用 profile | REQ-5 | mapped | bootstrap/status |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|---|---|---|---|---|---|
| REQ-1 | design §2 / selection-matrix | T01 | AS-BOOT-1 | implemented | mapped |
| REQ-2 | design §3 / selection-matrix | T02 | AS-BOOT-1 | implemented | mapped |
| REQ-3 | design §3 | T02 | AS-BOOT-2 | implemented | mapped |
| REQ-4 | design §4 | T03 | AS-ID-1 | implemented | mapped |
| REQ-5 | design §5 | T04 | AS-REUSE-1 | implemented | mapped |
