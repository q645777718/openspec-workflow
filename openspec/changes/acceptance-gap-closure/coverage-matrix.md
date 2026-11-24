# Coverage Matrix: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Owner**: `testing-integration`
**落点提示**: G3 证据副本见 `evidence/coverage-matrix.md`。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-1 | INV-2 | 负：评分表留空一行 → 拒绝统计 | T-IBE-01 | L1 | `python3 eval/intent/runner/intent_eval.py validate --suite blind` → 空行变体非零 | planned |
| REQ-1 | INV-1 | 正：12 条盲测 + 18 条回归全填 | T-IBE-02 | L1 | `... validate --suite legacy` → 0 | planned |
| REQ-2 | INV-4 | 负：只有修后 PASS 无修前 FAIL → 不满足 | T-IBE-03 | L1 | `... retest known-miss --require-before-fail` → 缺修前记录则非零 | planned |
| REQ-2 | INV-4 | 正：修前 FAIL、修后 PASS | T-IBE-04 | L1 | `... retest known-miss` → before=FAIL after=PASS | planned |
| REQ-3 | INV-8 | 负：impact 缺 diff 文件 → 对账 FAIL | T-JIE-01 | L2 | `bash scripts/java-impact-diff-check.sh` → missing 非空 | planned |
| REQ-3 | INV-8 | 正：impact ⊇ diff 且无 extra | T-JIE-02 | L2 | 同上 → matched 全列、missing=0 | planned |
| REQ-3 | — | 负：编译或用例失败 → 非零 | T-JIE-03 | L2 | `mvn -B test` 变异后 → BUILD FAILURE | planned |
| REQ-3 | — | 正：构建与测试全绿 | T-JIE-04 | L2 | `mvn -B test` → Tests run, Failures: 0 | planned |
| REQ-4 | INV-6 | 负：重复投递 → 只生效一次 | T-JIE-05 | L2 | `mvn -B -Dtest=...duplicateDeliveryAppliedOnce test` → OK | planned |
| REQ-4 | INV-5 | 负：乱序 v3→v1 → 保持 v3 | T-JIE-06 | L2 | `mvn -B -Dtest=...outOfOrderKeepsNewerStatus test` → OK | planned |
| REQ-4 | INV-7 | 负：回滚后重投 → 恰好一次 | T-JIE-07 | L2 | `mvn -B -Dtest=RestartRecoveryTest#rollbackThenRedeliverExactlyOnce test` → OK | planned |
| REQ-4 | INV-7 | 负：跨 context 重启 → 恰好一次 | T-JIE-08 | L3 | `mvn -B -Dtest=RestartRecoveryTest#restartKeepsStateAndAppliesOnce test` → OK | planned |
| REQ-4 | INV-6 | 负：两消费者 → 不重复生效 | T-JIE-09 | L3 | `mvn -B -Dtest=...twoConsumersNoDoubleApply test` → OK | planned |
| REQ-5 | — | 负：无分布式特征仍声称 → 不满足 | T-JIE-10 | L1 | `evidence/java/trait-check.md` 判定表含反例行 | planned |
| REQ-5 | — | 正：异步+共享状态+多消费者判定 | T-JIE-11 | L1 | 同上 | planned |
| REQ-6 | INV-9 | 负：「是 + planned」→ 判矛盾 | T-TER-01 | L1 | `python3 scripts/verify.py test-evidence --strict` → 变异行 FAIL | planned |
| REQ-6 | INV-9 | 正：声明均有证据或明确 N/A/planned | T-TER-02 | L1 | 同上 → PASS | planned |
| REQ-7 | INV-10 | 负：100001 行 → 413 | T-OE-01 | L2 | `python3 -m unittest ... -k row_cap` → OK（413） | planned |
| REQ-7 | INV-10 | 正：100k 行 P95 ≤ 30s | T-OE-02 | L2 | `python3 -m unittest ... -k perf_100k` → OK | planned |
| REQ-8 | INV-9 | 负：planned 计为通过 → selftest 抓 | T-TER-03 | L2 | `python3 scripts/verify.py selftest` → 新变异用例通过 | planned |
| REQ-8 | INV-9 | 正：selftest 全绿 | T-TER-04 | L2 | `python3 scripts/verify.py selftest` → exit 0 | planned |
| REQ-9 | — | 负：有 FAIL 仍写 all pass → 不成立 | T-AGC-01 | L3 | `python3 scripts/verify.py all` → 分组三态含 fail 时不得判 pass | planned |
| REQ-9 | — | 正：五项运行落盘 | T-AGC-02 | L3 | `evidence/verify-all.txt` / `verify-selftest.txt` / dogfood / java / report | planned |
