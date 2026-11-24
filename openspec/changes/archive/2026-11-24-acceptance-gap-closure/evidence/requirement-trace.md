# Requirement Trace: acceptance-gap-closure（G3 副本）

**Change**: `acceptance-gap-closure`
**用途**: G3 核对 REQ→测试/证据；G2 副本见 change 根 `requirement-trace.md`。

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 | design §1/§7；ADR-0008 | T06 | AS-IBE-1 / `test_intent_runner_complete` | `eval/intent/` + `evidence/intent/runner.txt` | verified |
| REQ-2 | design §5/§7 | T07 | AS-IBE-4 / `test_known_miss_before_fail_after_pass` | `eval/intent/runs/known-miss-before-after.md` | verified |
| REQ-3 | design §1/§4/§6；ADR-0007 | T01,T02,T05 | AS-JIE-2 / `test_impact_diff_reconciles` | `evidence/codegraph/impact-diff-check.txt` | verified |
| REQ-4 | design §6/§14 | T03 | AS-JIE-3/4 / `OrderEventConsumerIntegrationTest` + `RestartRecoveryTest` | `evidence/java/integration-tests.txt`、`restart-tests.txt` | verified |
| REQ-5 | design §1/§6 | W0,T01 | AS-JIE-5 / `test_trait_check_recorded` | `evidence/java/trait-check.md` | verified |
| REQ-6 | design §7/§9 | T08 | AS-TER-1 / `test_claims_ledger_backed` | `docs/examples/order-export/claims-ledger.md` | verified |
| REQ-7 | design §2 | T09 | AS-OE-1 / `test_perf_100k_p95_under_30s` | `evidence/perf/order-export-100k.json` | verified |
| REQ-8 | design §7；ADR-0009 | T10 | AS-TER-2 / `test_test_evidence_strict_passes` | `evidence/gates/test-evidence.txt` | verified |
| REQ-9 | design §12/§14 | T10 | AS-AGC-1 / `test_acceptance_artifacts_present` | `acceptance-report.md` + `evidence/verify-all.txt` | verified |
