# CodeGraph 对编码决策的实际影响

**Change**: `acceptance-gap-closure`
**CodeGraph 版本**: 1.6.2（`scripts/codegraph.pin`）
**索引**: 20 files / 274 nodes / 378 edges（`evidence/codegraph/status.txt`）

## 决策 1：事务边界放在 service，ack 放在 consumer

- 查询：`codegraph callees applyEvent` → 8 个被调用符号，覆盖 `findForUpdate` / `updateStatus` / `applied` / `rejected` / `tryInsert` / `exists`。
- 含义：一次业务应用横跨三张表的写操作都在 `applyEvent` 内，因此事务注解必须落在 service，而不是 consumer；consumer 只负责解析与 ack。
- 结果：`RestartRecoveryTest#rollbackThenRedeliverExactlyOnce` 能观察到「回滚后重投恰好一次」。

## 决策 2：唯一写入口是 Kafka 消费者，无独立读入口

- 查询：`codegraph callers applyEvent` → 5 个调用者：`OrderEventConsumer.onMessage` 与 4 个测试方法；无其它写入口（无 HTTP 控制器）。
- 含义：状态写入口只有一个（消费者）；读回由测试直接通过 repository 断言，不需要额外读入口或锁。
- 结果：`twoConsumersNoDoubleApply` 用两个同进程消费者覆盖并发写；无读入口参与写路径。

## 决策 3：影响面与 diff 对账

- 查询：`codegraph impact applyEvent` → 3 个文件（service、service 测试、consumer）。
- 对账：`scripts/java-impact-diff-check.sh` 证明 impact ⊆ diff，且“既有修改文件 ⊆ impact”（本次为空，因为切片全为新增）；diff 中未被 impact 列出的新增文件均为 applyEvent 的**正向依赖**（repos/domain/config/build），已由脚本逐项列出。
- 结果：没有「CodeGraph 认为受影响但没改」的文件；对既有文件而言也没有「改了但 impact 未列出」的文件。

## 边界

- 本切片为新建工程，impact 的反向依赖集天然较小；对既有工程，impact 集应显著小于 diff 集。
- Spring 注解装配不在静态图中，故用集成测试补证（与 `design.md` §6 的「静态图盲区」一致）。
