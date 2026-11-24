# Coverage Matrix: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Owner**: `testing-integration`
**落点提示**: G3 证据副本见 `evidence/coverage-matrix.md`。
**纪律**: `passing` 行必须在 `evidence/test-results.md` 明细中有同 ID 的 pass 行；`gap` 行必须有 owner/处置。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-1 | INV-2 | 负：评分表留空一行 → 拒绝统计 | T-IBE-01 | L1 | `python3 -m unittest tests.test_acceptance_gap_closure.IntentEvidenceTest.test_intent_rejects_empty_row -v` → OK | passing |
| REQ-1 | INV-1 | 正：13 条盲测 + 18 条回归全填 | T-IBE-02 | L1 | `... IntentEvidenceTest.test_intent_runner_complete -v` → OK | passing |
| REQ-2 | INV-4 | 负：只有修后 PASS 无修前 FAIL → 不满足 | T-IBE-03 | L1 | `... test_known_miss_before_fail_after_pass -v` → OK（断言 before=FAIL） | passing |
| REQ-2 | INV-4 | 正：修前 FAIL、修后 PASS | T-IBE-04 | L1 | 同上 → OK（retest exit 0） | passing |
| REQ-3 | INV-8 | 负：impact 含 diff 外文件 → 对账 FAIL | T-JIE-00 | L2 | `... JavaEvidenceTest.test_impact_diff_detects_missing_file -v` → OK | passing |
| REQ-3 | INV-8 | 正：impact ⊆ diff 且结构断言齐 | T-JIE-01 | L2 | `... test_impact_diff_reconciles -v` → OK；`evidence/codegraph/impact-diff-check.txt` | passing |
| REQ-3 | — | 正：单元测试构建与通过 | T-JIE-02 | L2 | `cd examples/java-order-service && mvn -B test` → 11 tests, Failures: 0 | passing |
| REQ-4 | INV-6 | 负：重复投递 → 只生效一次 | T-JIE-03 | L2 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest#duplicateDeliveryAppliedOnce test` → OK | passing |
| REQ-4 | INV-5 | 负：乱序 v3→v1 → 保持 v3 | T-JIE-04 | L2 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest#outOfOrderKeepsNewerStatus test` → OK | passing |
| REQ-4 | INV-7 | 负：回滚后重投 → 恰好一次 | T-JIE-05 | L2 | `mvn -B -Dtest=RestartRecoveryTest#rollbackThenRedeliverExactlyOnce test` → OK | passing |
| REQ-4 | INV-7 | 负：跨 context 重启 → 恰好一次 | T-JIE-06 | L3 | `mvn -B -Dtest=RestartRecoveryTest#restartKeepsStateAndAppliesOnce test` → OK | passing |
| REQ-4 | INV-6 | 负：两消费者 → 不重复生效 | T-JIE-07 | L3 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest#twoConsumersNoDoubleApply test` → OK | passing |
| REQ-5 | — | 负：无特征仍声称 → 不满足（N/A 路径须登记） | T-JIE-08 | L1 | `... JavaEvidenceTest.test_trait_check_recorded -v` → OK（含「如果判定为 N/A」段） | passing |
| REQ-5 | — | 正：异步+共享状态+多消费者判定 | T-JIE-09 | L1 | 同上；`evidence/java/trait-check.md` | passing |
| REQ-6 | INV-9 | 负：「是 + planned」→ selftest 抓住 | T-TER-00 | L1 | `python3 scripts/verify.py selftest` 新变异用例；`evidence/verify-selftest.txt`；owner=testing-integration；处置=负样本由 selftest 覆盖 | gap |
| REQ-6 | INV-9 | 正：声明台账每项有状态与证据 | T-TER-02 | L1 | `... ClaimsEvidenceTest.test_claims_ledger_backed -v` → OK | passing |
| REQ-7 | INV-10 | 负：100001 行 → 413 | T-OE-01 | L2 | `PYTHONPATH=examples/order_export python3 -m unittest ... -k row_cap` → OK（413） | passing |
| REQ-7 | INV-10 | 正：100k 行 P95 ≤ 30s | T-OE-02 | L2 | `... -k perf_100k` → OK；`evidence/perf/order-export-100k.json` | passing |
| REQ-8 | INV-9 | 负：planned 计为通过 → selftest 抓住 | T-TER-03 | L2 | `python3 scripts/verify.py selftest`；owner=testing-integration；处置=selftest 负样本 | gap |
| REQ-8 | INV-9 | 正：`test-evidence --strict` 绿 | T-TER-04 | L2 | `python3 scripts/verify.py test-evidence --strict` → PASS | passing |
| REQ-9 | — | 负：有 FAIL 仍写 all pass → 不成立 | T-AGC-01 | L3 | 验收报告逐项三态 + 分组汇总；owner=testing-integration；处置=报告核对 | gap |
| REQ-9 | — | 正：五项运行产物落盘 | T-AGC-02 | L3 | 产物落盘后由 `test_acceptance_artifacts_present` 核对；owner=testing-integration；处置=证据未齐前保持 gap | gap |
