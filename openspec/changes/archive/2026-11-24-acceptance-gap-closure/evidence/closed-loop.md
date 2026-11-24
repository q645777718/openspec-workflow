# 闭环 hop 证据（Java 切片）

**Change**: `acceptance-gap-closure`
**主责**: `testing-integration`（实现者只草拟 hop，不自判 WIRED）
**结论域**: WIRED / BROKEN / N/A

| hop-id | 声明边（from → to） | 来源 | CodeGraph / 测试命令摘要 | 结论 | 处置 |
|--------|---------------------|------|---------------------------|------|------|
| H1 | 测试生产者 → Kafka topic `order.status.events` | IX1 / AS-JIE-3 | `codegraph explore "order status event consumer"` → 23 symbols / 4 files；集成测试真实发送 | WIRED | — |
| H2 | Kafka topic → `OrderEventConsumer.onMessage` | AS-JIE-3 | `codegraph callers applyEvent` → `onMessage` @ `OrderEventConsumer.java:26` | WIRED | — |
| H3 | `OrderEventConsumer` → `OrderStatusService.applyEvent` | AS-JIE-3 | `codegraph callees applyEvent` → `findForUpdate` / `updateStatus` / `applied` / `tryInsert` | WIRED | — |
| H4 | `OrderStatusService` → H2 三表 | AS-JIE-4 | `codegraph impact applyEvent` → service/test/consumer；`mvn -B -Dtest=RestartRecoveryTest test` 断言状态与计数 | WIRED | — |

## 证据文件

- `evidence/codegraph/explore.txt`
- `evidence/codegraph/callers-applyEvent.txt`
- `evidence/codegraph/callees-applyEvent.txt`
- `evidence/codegraph/impact-applyEvent.txt`
- `evidence/codegraph/impact-diff-check.txt`
- `evidence/java/integration-tests.txt`
- `evidence/java/restart-tests.txt`

## 未处理 BROKEN

无。主路径无 BROKEN，无需 `ACCEPT_WITH_RISKS`。
