# Requirement Trace: codebase-aware-workflow-orchestration

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|---|---|---|---|---|
| INT-1 | 流水线理解目标项目与已有能力 | REQ-1 | mapped | clarify.md §0″/§1′ |
| INT-1 | 流水线理解目标项目与已有能力 | REQ-2 | mapped | clarify.md §0″/§1′ |
| INT-1 | 流水线理解目标项目与已有能力 | REQ-3 | mapped | clarify.md §0″/§1′ |
| INT-1 | 流水线理解目标项目与已有能力 | REQ-15 | mapped | clarify.md §0″/§1′ |
| INT-2 | 理解用户真实需求并达成共同理解 | REQ-4 | mapped | clarify.md §0″/§1′ |
| INT-2 | 理解用户真实需求并达成共同理解 | REQ-5 | mapped | clarify.md §0″/§1′ |
| INT-2 | 理解用户真实需求并达成共同理解 | REQ-6 | mapped | clarify.md §0″/§1′ |
| INT-2 | 理解用户真实需求并达成共同理解 | REQ-7 | mapped | clarify.md §0″/§1′ |
| INT-2 | 理解用户真实需求并达成共同理解 | REQ-8 | mapped | clarify.md §0″/§1′ |
| INT-2 | 理解用户真实需求并达成共同理解 | REQ-10 | mapped | clarify.md §0″/§1′ |
| INT-2 | 理解用户真实需求并达成共同理解 | REQ-11 | mapped | clarify.md §0″/§1′ |
| INT-3 | 重大决策由真实用户确认且不可绕过 | REQ-11 | mapped | clarify.md §0″/§1′ |
| INT-3 | 重大决策由真实用户确认且不可绕过 | REQ-12 | mapped | clarify.md §0″/§1′ |
| INT-3 | 重大决策由真实用户确认且不可绕过 | REQ-14 | mapped | clarify.md §0″/§1′ |
| INT-4 | 需求来源与假设可追溯、不混淆 | REQ-9 | mapped | clarify.md §0″/§1′ |
| INT-4 | 需求来源与假设可追溯、不混淆 | REQ-13 | mapped | clarify.md §0″/§1′ |
| INT-5 | 优先复用已有代码并遵循项目架构 | REQ-16 | mapped | clarify.md §0″/§1′ |
| INT-5 | 优先复用已有代码并遵循项目架构 | REQ-15 | mapped | clarify.md §0″/§1′ |
| INT-6 | 以真实测试与独立验收保证交付 | REQ-17 | mapped | clarify.md §0″/§1′ |
| INT-6 | 以真实测试与独立验收保证交付 | REQ-18 | mapped | clarify.md §0″/§1′ |
| INT-6 | 以真实测试与独立验收保证交付 | REQ-19 | mapped | clarify.md §0″/§1′ |
| INT-6 | 以真实测试与独立验收保证交付 | REQ-20 | mapped | clarify.md §0″/§1′ |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | open |
|---|---|---|---|---|---|
| REQ-1 | 待 Phase 1 | T02 | AS-PROFILE | evidence/capability-gap-matrix.md C1 | open |
| REQ-2 | 待 Phase 1 | T02 | AS-CG-LIFE | 同 C2 | open |
| REQ-3 | 待 Phase 1 | T02,T03 | AS-CG-KNOW | 同 C3 | open |
| REQ-4 | 待 Phase 1 | T03 | AS-INTENT | 同 C4 | open |
| REQ-5 | 待 Phase 1 | T03 | AS-IMPLICIT | 同 C5 | open |
| REQ-6 | 待 Phase 1 | T04 | AS-INTERVIEW | 同 C6 | open |
| REQ-7 | 待 Phase 1 | T04 | AS-QCLASS | 同 C7 | open |
| REQ-8 | 待 Phase 1 | T04 | AS-DOR | 同 C8 | open |
| REQ-9 | 待 Phase 1 | T05 | AS-LEDGER | 同 C9 | open |
| REQ-10 | 待 Phase 1 | T06 | AS-ADVERSARY | 同 C10 | open |
| REQ-11 | 待 Phase 1 | T07 | AS-BASELINE | 同 C11 | open |
| REQ-12 | 待 Phase 1 | T08 | AS-G0 | 同 C12 | open |
| REQ-13 | 待 Phase 1 | T09 | AS-CHANGE-IMPACT | 同 C13 | open |
| REQ-14 | 待 Phase 1 | T10 | AS-HOST | 同 C14 | open |
| REQ-15 | 待 Phase 1 | T11 | AS-CTX | 同 C15 | open |
| REQ-16 | 待 Phase 1 | T12 | AS-REUSE | 同 C16 | open |
| REQ-17 | 待 Phase 1 | T13 | AS-WIRING | 同 C17 | open |
| REQ-18 | 待 Phase 1 | T14 | AS-EFF | 同 C18 | open |
| REQ-19 | 待 Phase 1 | T15,T16 | AS-SCEN1..12 | 同 §3/§4 | open |
| REQ-20 | 待 Phase 1 | T17,T20 | AS-AB,AS-INDEP | 同 §5 | open |
