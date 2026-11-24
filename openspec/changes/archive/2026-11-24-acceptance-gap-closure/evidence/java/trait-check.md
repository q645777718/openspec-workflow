# 分布式特征判定（REQ-5）

**Change**: `acceptance-gap-closure`
**结论**: **有分布式特征** → 必须做乱序/重复与重启/部分失败案例；不写 N/A。

| 信号 | 是否存在 | 证据 |
|------|----------|------|
| 异步消息 | 是 | `OrderEventConsumer` 用 `@KafkaListener` 消费真实嵌入式 broker；`evidence/java/integration-tests.txt` |
| 共享持久状态 | 是 | `orders` / `processed_events` / `audit` 三张 H2 表；`src/main/resources/schema.sql` |
| 多消费者（同进程） | 是 | `spring.kafka.listener.concurrency=2`；同一 eventId 投到分区 0 与 1（`twoConsumersNoDoubleApply`）；非多进程/JVM |
| 重试/重投 | 是 | 手动 ack + `DefaultErrorHandler(FixedBackOff(0,3))`；`rollbackThenRedeliverExactlyOnce` |
| 重启 | 是 | 文件型 H2 + 两次 Spring context 启动（`restartKeepsStateAndAppliesOnce`） |

## 如果判定为 N/A，依据会是什么（本 change 未使用）

- 纯同步计算、无消息、无共享可变状态、无重试 → 才可写 N/A；且必须另选一个有特征的切片补测。
- 本切片不满足上述任一「无」的条件，因此 N/A 路径**不适用**；未为填模板虚构要求。

## 判定过程的边界

- 「重启」覆盖的是 **Spring context 重启**，不是 JVM 崩溃；该限制在 `RestartRecoveryTest` 注释与验收报告中声明。
- 未覆盖：跨机房、Kafka 分区再均衡、真实网络分区（属 planned/部署依赖）。
