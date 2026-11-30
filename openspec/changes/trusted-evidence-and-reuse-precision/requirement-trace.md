# Requirement Trace: trusted-evidence-and-reuse-precision

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|---|---|---|---|---|
| INT-1 | NEW 查询证据不可伪造 | REQ-T1 | mapped | clarify.md §0″ |
| INT-1 | 自声明 legacy 不能关闭强制能力 | REQ-T2 | mapped | clarify.md §0″ |
| INT-1 | 同名声明不被当作复用 | REQ-T3 | mapped | clarify.md §0″ |
| INT-1 | 修复在真实入口生效且不回退 | REQ-T4 | mapped | clarify.md §0″ |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|---|---|---|---|---|---|
| REQ-T1 | design §4 S1 / §5 D1 / selection-matrix B | T01 | AS-T1-1 | evidence/test-results.md；tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests | mapped |
| REQ-T2 | design §4 S2 / §5 D2 / selection-matrix B | T02 | AS-T2-1 | evidence/test-results.md；tests...LegacyRegistryTests | mapped |
| REQ-T3 | design §4 S3 / §5 D3 / selection-matrix B | T03 | AS-T3-1 | evidence/test-results.md；tests...ReferenceEvidenceTests | mapped |
| REQ-T4 | design §4 S1–S3 / §14 | T04 | AS-T4-1 | evidence/test-results.md；tests...EntryPointTests | mapped |
