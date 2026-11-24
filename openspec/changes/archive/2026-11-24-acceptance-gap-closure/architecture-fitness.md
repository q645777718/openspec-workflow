# Architecture Fitness: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。
**分级**: 默认 advisory；`verify.py architecture-fitness --strict` 升 FAIL。

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | 集成测试不得依赖 Docker | proposal §3 候选 B 否决 | `docker info >/dev/null 2>&1; echo $?` → 非 0 时测试仍须绿：`mvn -B test` | 每次 PR |
| C2 | 故障用例不得以 sleep 等待 | `fault-derivation` 纪律 | `rg -n "Thread\.sleep|Thread\.sleep\(" examples/java-order-service/src` → 0 行 | 每次 PR |
| C3 | 声明不得超出证据 | REQ-8 | `python3 scripts/verify.py test-evidence --strict` | 每次 PR |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 幂等 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest#duplicateDeliveryAppliedOnce test` | 每次 PR；断言 `Tests run: 1, Failures: 0` 且 processed 行数=1 | `evidence/java/integration-tests.txt` |
| QAS-2 乱序 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest#outOfOrderKeepsNewerStatus test` | 每次 PR；断言最终 status=SHIPPED、rejected 审计=1 | `evidence/java/integration-tests.txt` |
| QAS-3 恢复 | `mvn -B -Dtest=RestartRecoveryTest test` | 每次 PR；断言副作用计数=1 | `evidence/java/restart-tests.txt` |
| QAS-4 性能 | `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/acceptance-gap-closure/evidence/perf/order-export-100k.json` | 每次 PR；断言 P95 ≤ 30s | `evidence/perf/order-export-100k.json` |
| QAS-5 评测完整性 | `python3 eval/intent/runner/intent_eval.py validate` | 每次评测；断言空缺行=0 | `evidence/intent/runner.txt` |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 Kafka 消费边界 | 是 | `codegraph callers applyEvent` | 5 个调用者：`onMessage` + 4 个测试方法（`evidence/codegraph/callers-applyEvent.txt`） | — |
| S2 持久化边界 | 是 | `codegraph impact OrderStatusService` | 17 个受影响符号，覆盖 service/test/consumer；`impact applyEvent` 3 文件 6 符号（`evidence/codegraph/impact-class.txt`、`impact-applyEvent.txt`） | — |
| S3 评测输入/答案边界 | 否 | `python3 eval/intent/runner/intent_eval.py check-leakage` | 13 个盲测输入，命中 0（`evidence/intent/runner.txt`） | 非运行时 seam；由泄漏检查替代 |

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| ADR-0007 | 是 | 有 | 有 | Java 切片栈 |
| ADR-0008 | 是 | 有 | 有 | 盲测方法 |
| ADR-0009 | 是 | 有 | 有 | 校验器增强方式 |
