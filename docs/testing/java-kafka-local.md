# Java / Kafka 本机自动化测试

本文件说明 `examples/java-order-service` 的本机 Kafka 测试矩阵、启动方式、边界与
NOT EVALUATED 项。测试使用 **Embedded Kafka**（`spring-kafka-test`），不需要 Docker
或真实多机集群。

## 快速运行

```bash
bash scripts/java-kafka-local.sh
```

或只跑某个类：

```bash
cd examples/java-order-service
mvn -B -q -Dtest=MultiConsumerInstanceTest test
mvn -B -q -Dtest=RebalanceContinuationTest test
mvn -B -q -Dtest=OrderEventConsumerIntegrationTest test
mvn -B -q -Dtest=RestartRecoveryTest test
```

前置：Java 21、Maven 3.9+。Maven 首次运行可能需要下载依赖；测试期间不需要 Docker、
不需要外部 broker。

## 覆盖矩阵

| 用例 | 类 / 方法 | 断言的是业务结果 |
|------|-----------|------------------|
| 同一 eventId 重复投递 | `OrderEventConsumerIntegrationTest#duplicateDeliveryAppliedOnce` | 审计 applied=1；订单状态不被第二次投递改写 |
| 旧事件晚到 | `#outOfOrderKeepsNewerStatus` | 新 version 保持；旧事件只产生 rejection 审计 |
| 两分区/两个消费者实例 | `#twoConsumersNoDoubleApply` | delivery=2、applied=1、processed=1 |
| 独立消费者实例（两个 Spring context） | `MultiConsumerInstanceTest#twoIndependentConsumerInstancesApplyOnce` | 同一 group 两实例共享 file DB；applied=1、processed=1 |
| 再均衡后继续消费 | `RebalanceContinuationTest#rebalanceKeepsProcessingAndOffsets` | 关闭一个实例后另一个接管两个分区；新消息落库、offset 前进、旧 eventId 不重复应用 |
| 恶意/畸形消息 | `#malformedEventDoesNotCorruptState` | 坏消息不阻断后续合法事件；订单状态正确 |
| 回滚后重投 | `RestartRecoveryTest#rollbackThenRedeliverExactlyOnce` | 事务回滚 + 重投后 applied=1 |
| Spring context 重启 | `RestartRecoveryTest#restartKeepsStateAndAppliesOnce` | file DB 状态保留；重复 eventId 不重复应用 |

## 明确边界（不得据此宣称已覆盖）

- **不是多机/多进程**：`MultiConsumerInstanceTest` 与 `RebalanceContinuationTest` 是
  同一 JVM 内的两个独立 Spring context/消费者实例，不是独立 JVM 进程，也不是多主机。
- **不是 JVM 崩溃恢复**：`RestartRecoveryTest` 重启的是 Spring context，不是 `kill -9`
  JVM 后重启；真实进程崩溃恢复 = **NOT EVALUATED**。
- **不是网络故障注入**：本机没有 Docker/Toxiproxy，应用与 broker 之间的断连/延迟
  未执行 = **NOT EVALUATED**。具备条件时可在同一测试类上增加代理/故障注入入口。
- **没有 DLQ**：`AppConfig` 定义了 `FixedBackOff(0, 3)` 的有限重试；重试耗尽后由
  `DefaultErrorHandler` 处理，仓库没有独立 DLQ/隔离表实现。因此“进入 DLQ” = **N/A
  / 未实现**；已覆盖的是“坏消息不阻断后续事件”。
- **不是生产规模/压测**：单机 Embedded Kafka，不覆盖吞吐、跨机复制、真实磁盘故障。

## 证据

本机最近一次运行的原始输出保存于：

- `docs/testing/evidence/java-kafka-local/mvn-test.log`
- `docs/testing/evidence/java-kafka-local/surefire-summary.txt`
- `docs/testing/evidence/java-kafka-local/environment.txt`

CodeGraph 本地复跑输出保存于：

- `docs/testing/evidence/codegraph-local/init.txt`
- `docs/testing/evidence/codegraph-local/status.txt`
- `docs/testing/evidence/codegraph-local/explore.txt`
- `docs/testing/evidence/codegraph-local/callers-applyEvent.txt`
- `docs/testing/evidence/codegraph-local/callees-applyEvent.txt`
- `docs/testing/evidence/codegraph-local/impact-applyEvent.txt`

清理：测试使用 JUnit `@TempDir` 的临时 H2；Maven 构建产物在
`examples/java-order-service/target/`，可按需删除。测试不会写入生产数据库或外部 broker。
