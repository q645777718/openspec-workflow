# Test Results: acceptance-gap-closure

## 汇总

| 字段 | 值 |
|------|----|
| 命令 | `python3 -m unittest tests.test_acceptance_gap_closure -v`；`(cd examples/java-order-service && mvn -B test)`；`PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -v` |
| 时间 | 2026-11-24T16:42+0800 |
| 通过 | 46 |
| 失败 | 0 |
| 跳过 | 0 |

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-IBE-01 | pass | test | `tests.test_acceptance_gap_closure.IntentEvidenceTest.test_intent_rejects_empty_row` |
| T-IBE-02 | pass | test | `IntentEvidenceTest.test_intent_runner_complete` |
| T-IBE-03 | pass | test | `IntentEvidenceTest.test_known_miss_before_fail_after_pass` |
| T-IBE-04 | pass | test | `IntentEvidenceTest.test_known_miss_before_fail_after_pass` |
| T-JIE-00 | pass | test | `JavaEvidenceTest.test_impact_diff_detects_missing_file` |
| T-JIE-01 | pass | test | `JavaEvidenceTest.test_impact_diff_reconciles` |
| T-JIE-02 | pass | test | `mvn -B test` → 11 tests（其中 OrderStatusServiceTest 4） |
| T-JIE-03 | pass | test | `OrderEventConsumerIntegrationTest#duplicateDeliveryAppliedOnce` |
| T-JIE-04 | pass | test | `OrderEventConsumerIntegrationTest#outOfOrderKeepsNewerStatus` |
| T-JIE-05 | pass | test | `RestartRecoveryTest#rollbackThenRedeliverExactlyOnce` |
| T-JIE-06 | pass | test | `RestartRecoveryTest#restartKeepsStateAndAppliesOnce` |
| T-JIE-07 | pass | test | `OrderEventConsumerIntegrationTest#twoConsumersNoDoubleApply` |
| T-JIE-08 | pass | test | `JavaEvidenceTest.test_trait_check_recorded` |
| T-JIE-09 | pass | test | `JavaEvidenceTest.test_trait_check_recorded` |
| T-TER-02 | pass | test | `ClaimsEvidenceTest.test_claims_ledger_backed` |
| T-OE-01 | pass | test | `examples/order_export/tests` → `test_row_cap_413` |
| T-OE-02 | pass | test | `examples/order_export/tests` → `test_perf_100k_p95_under_30s` |
| T-TER-04 | pass | test | `ClaimsEvidenceTest.test_test_evidence_strict_passes` |
| T-AGC-02 | pass | test | `ClaimsEvidenceTest.test_acceptance_artifacts_present` |

## 说明

- 三条 `gap` 行（T-TER-00 / T-TER-03 / T-AGC-01）不在本明细，状态为 gap 且 coverage 已写 owner/处置。
- tail 已齐：`acceptance-report.md` / `verify-all.txt` / `verify-selftest.txt` 均存在，`test_acceptance_artifacts_present` 转 pass。
- Java 集成与故障用例来自真实 `mvn -B test`；Python 侧来自标准库 unittest；无 static-check 冒充 test。
