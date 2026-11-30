# Requirement Trace: expert-context-governance

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|---|---|---|---|---|
| INT-1 | 专家级上下文继承、传递与隔离治理 | REQ-1 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-2 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-3 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-4 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-5 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-6 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-7 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-8 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-9 | mapped | clarify.md §0″ |
| INT-1 | 同上 | REQ-10 | mapped | clarify.md §0″ |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|---|---|---|---|---|---|
| REQ-1 | design D1 / selection-matrix | T01,T02 | AS-CTX-1,V1-R1-1/2 | test_context_governance | verified |
| REQ-2 | design D2 / selection-matrix | T01,T03 | AS-CTX-2,V1-R2-1/2 | test_artifact_only/E2E | verified |
| REQ-3 | design D2 / selection-matrix | T01 | AS-CTX-6,V1-R3-1 | test_missing_decisions | verified |
| REQ-4 | design D1 / selection-matrix | T01,T03 | AS-CTX-7,V1-R4-1 | test_fresh/E2E | verified |
| REQ-5 | design D3 / selection-matrix | T01,T02,T03 | AS-CTX-3/10,V1-R5-1/2 | test_session/E2E | verified |
| REQ-6 | design D4 / selection-matrix | T01 | AS-CTX-9,V1-R6-1/2 | test_selective/budget | verified |
| REQ-7 | design D5 / selection-matrix | T01,T03 | AS-CTX-2,V1-R7-1 | provenance tests | verified |
| REQ-8 | design D4 / selection-matrix | T01,T02 | AS-CTX-8/9,V1-R8-1 | contamination/protocol tests | verified |
| REQ-9 | design S5 / selection-matrix | T03 | AS-CTX-5,V1-R9-1 | context_governance_e2e | verified |
| REQ-10 | design S5 / selection-matrix | T03 | AS-CTX-1..10,V1-R10-1 | docs/ext/context-governance.md | verified |
