# Design: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**范围权威**: `proposal.md` + Phase 0 决策 D1–D5 + ADR-0007/0008/0009
**前置假设**: A1（Maven 可达）、A2（嵌入式 Kafka 可启动）、A5（CodeGraph 可索引 Java）

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | 证据生成（java/bench/intent）→ 证据落盘 → 校验器核对形状与矛盾 → 三态报告 |
| 关键 seam | S1 消息消费边界；S2 持久化边界；S3 评测输入/答案边界 |
| 难回退决策 | D1 Java 切片栈（ADR-0007）；D5 扩展既有校验器而非新增子命令（ADR-0009） |
| 人读 brief | 已与本设计同轮产出：`human-brief.md` |
| 构成深度 | 权威见 `constituent-depth.md`；本设计只摘要 |
| 业务落地 | 权威见拆解 §7；本设计 §3′ 说明机制如何支撑 |

## 0. 填写顺序

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|-------|
| S1 | §1 Overview + Non-Goals / 主路径 | 范围遗漏或越界 | human-ok |
| S2 | §4 Seams + §7 API/Contract | 边界与兼容性 | human-ok |
| S3 | §2 QAS + §3 候选 + §5 决策/ADR | 难回退是否够硬 | human-ok |
| S4 | §6 失败模式 + §10 W0 + §12 落地顺序 + §14 逻辑流 | 逻辑断层与闭环 | human-ok |
| S5 | 转入 `acceptance-samples.md` + `execution-contract.md` | 可测性与票粒度 | human-ok |

> 状态行仅会话提示；权威状态仍在 workpad。

## 1. Architecture Overview

三个互不耦合的证据子系统共用一套「证据落盘 + 校验」纪律：

```text
[intent blind inputs] → [model run] → [scorecard] → [runner 校验] ─┐
[Kafka 消费者] → [OrderStatusService] → [H2] → [测试断言（仓储读回）] ─┼→ [evidence/*] → [verify.py] → [acceptance-report]
[order_export module] → [bench 20 samples] → [perf json] ───────────┘
```

- Java 子系统：`OrderEventConsumer`（唯一写入口）→ `OrderStatusService.applyEvent`（幂等 + 版本单调 + 审计）→ `OrderRepository` / `ProcessedEventRepository` / `AuditRepository`（JdbcTemplate，文件型 H2）；`OrderEventConsumer`（`@KafkaListener`，手动 ack，单条事务）从嵌入式 Kafka 消费 `order.status.events`。
- 评测子系统：`eval/intent/` 的 blind 输入与 answer key 分离；runner 只做机械校验。
- 对账子系统：`docs/examples/order-export/claims-ledger.md` + 活文档 test-strategy 三态 + 校验器矛盾判定。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 幂等 | 同一 eventId 重复投递 | 只生效一次 | 状态变更次数 =1；processed 行 =1 | 唯一约束 + 插入成功才应用 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest#duplicateDeliveryAppliedOnce test` |
| QAS-2 乱序 | v3 后到 v1 | 保持 v3，拒绝审计 +1 | 最终状态 + 拒绝计数 | 版本单调守卫 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest#outOfOrderKeepsNewerStatus test` |
| QAS-3 恢复 | 处理中失败/重启 | 重投后恰好一次 | 副作用计数 | 事务 + 手动 ack + 重试 | `mvn -B -Dtest=RestartRecoveryTest test` |
| QAS-4 性能 | 100k 行导出 | P95 ≤ 30s（参考实现） | 20 样本 P95 | 单遍生成 | `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/acceptance-gap-closure/evidence/perf/order-export-100k.json` |
| QAS-5 评测完整性 | 评分表有空格 | runner 拒绝统计 | 空缺行数 =0 | 完备校验 | `python3 eval/intent/runner/intent_eval.py validate` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 | 证据来源 | 本地满足硬约束? |
|------|----------|------|------|--------|-----------------|--------------|----------|------------------|
| A 本仓新建 Spring Boot 切片 | 仓库零 Java；需真实构建 | 离线可跑、可复现 | 非生产代码 | 高 | 采纳 | 用户提供真实仓库 | 本地（缓存检查） | 是 |
| B Testcontainers + Docker | 更贴近生产 | 真实 Kafka/Postgres | daemon 未运行 | 中 | 否决：环境不可跑 | 提供容器运行时 | 本地（`docker info` 失败） | 否 |
| C 扩充 Python 样例 | 成本低 | 快 | 正是要消除的缺陷 | 高 | 否决 | — | 本地 | 否 |
| D 本地 KRaft 独立进程（Java 回退） | 嵌入式 broker 若失败 | 仍用真实 Kafka | 启停脚本更重 | 高 | 备选 | A2 被证伪 | 本地 | 部分 |

## 3′. 机制如何支撑（业务落地支撑）

| 映射行 ID | 支撑说明（机制 → 可观察结果） |
|-----------|------------------------------|
| BL1 | 输入/答案分离 + 四项判定 → 可核对的问题发现能力 |
| BL2 | 真实构建 + CodeGraph impact ↔ diff → 结构证据与改动一致 |
| BL3 | 幂等表 + 版本守卫 + 条件等待 → 乱序/重复/恢复可稳定复现 |
| BL4 | claims ledger + 三态 + 矛盾判定 → 声明不能超过证据 |
| BL5 | 20 样本基准 + 环境戳 → P95 可复算 |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据（→ architecture-fitness） | 下游实现票 |
|------|------|----------------|----------|--------------------------------------|-----------|
| S1 | Kafka topic `order.status.events` | 事件字段 eventId/orderId/status/version；至少一次投递 | 删除消费者则乱序/重复用例失去入口 | `architecture-fitness` §3 行 S1 | T02,T03 |
| S2 | H2 持久化 | 幂等键唯一；状态按版本写；审计只追加 | 删除 processed 表则重复用例失败 | §3 行 S2 | T01,T03 |
| S3 | 评测输入/答案 | blind 输入不含答案键内容；评分表结构固定 | 删除答案键则无法判分 | §3 行 S3 | T06 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| Java 切片栈 | A/B/C | A | Docker 不可用；离线可跑 | ADR-0007 |
| 盲测方法 | 自动判分 / 人工评分+机械校验 | 人工评分+机械校验 | 意图判断不可机械化为通过率 | ADR-0008 |
| 校验器增强 | 新子命令 / 扩展 test-evidence | 扩展 test-evidence | 避免 AGENTS 规则层改动与运行时副本越界 | ADR-0009 |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 重复投递 | 至少一次语义 | 状态被重复应用 | processed 行数 >1 | 唯一约束 + 事务 |
| 乱序 | 分区内并发/重试 | 旧状态覆盖新状态 | 最终版本回退 | 版本单调守卫 |
| 处理中崩溃 | 事务中异常 | 部分写入/重复 | 审计与状态不一致 | 单事务 + 手动 ack + 重投 |
| 基准抖动 | 机器负载 | P95 误判 | 分布长尾 | 20 样本 + 记录环境；阈值 30s 远大于实测 |
| 校验器误判 | 声明行格式多样 | 误报矛盾 | advisory 记录 | 只判「是 + planned/N/A」明确矛盾 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | 是（新基础设施 Kafka/H2；跨进程事件；模块边界） |
| 查询 | `OrderStatusService`、`OrderEventConsumer`、`applyEvent` |
| 命令 | `codegraph init examples/java-order-service -y`；`codegraph explore "order status event consumer"`；`codegraph callers applyEvent`；`codegraph impact applyEvent` |
| 摘要 | 索引 20 files / 274 nodes / 379 edges；`callers applyEvent` = 5（含 `onMessage`）；`callees` = 8（含 findForUpdate/updateStatus/applied/rejected/tryInsert）；`impact` = 3 files / 6 symbols。原始输出见 `evidence/codegraph/` |
| 对设计的含义 | 确认 entry → service → repository → consumer 的边；若 impact 集缺 diff 文件则回 §4 调 seam |

## 7. API / Contract Changes

| 契约 | 变更 | 兼容性 | 验证 |
|------|------|--------|------|
| Kafka 事件 `order.status.events` | 新增（本切片内） | 新 topic | 集成测试消费真实 broker |
| Java 内部接口 `OrderStatusService.applyEvent(OrderEvent)` | 新增 | 新接口 | 单元 + 集成测试 |
| 盲测 runner CLI | 新增 | 新工具 | `intent_eval.py validate` |
| 声明台账格式 | 新增 | 新文档 | `verify.py test-evidence` |

**跨端契约适用？** 是（Kafka 事件即跨进程契约；无 HTTP/OpenAPI）。

## 8. Data Model Changes

```sql
CREATE TABLE orders (order_id VARCHAR PRIMARY KEY, tenant_id VARCHAR NOT NULL,
  status VARCHAR NOT NULL, version INT NOT NULL, updated_at TIMESTAMP NOT NULL);
CREATE TABLE processed_events (event_id VARCHAR PRIMARY KEY, order_id VARCHAR NOT NULL,
  processed_at TIMESTAMP NOT NULL);
CREATE TABLE audit (id BIGINT AUTO_INCREMENT PRIMARY KEY, order_id VARCHAR NOT NULL,
  action VARCHAR NOT NULL, detail VARCHAR, created_at TIMESTAMP NOT NULL);
CREATE TABLE delivery_log (id BIGINT AUTO_INCREMENT PRIMARY KEY, event_id VARCHAR NOT NULL,
  order_id VARCHAR NOT NULL, received_at TIMESTAMP NOT NULL);
```

幂等：`processed_events.event_id` 主键；状态写的版本判定在服务层（Java 守卫），`UPDATE` 本身不带版本谓词；审计只追加。`delivery_log` 只作为「每次投递都记录」的测试哨兵与可观测点，不参与业务判定，无生产保留策略。

**持久化适用？** 是。

## 9. Migration Strategy

无生产数据；测试用文件型 H2 每用例独立临时目录，无需迁移/回滚。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 嵌入式 Kafka + H2 + Spring Boot 在本机 JDK 21 能端到端跑通一条事件 |
| 最薄路径 | 测试生产者 → 嵌入式 broker → listener → service → H2 → 查询断言 |
| 退出判据 | `mvn -B -Dtest=WalkingSkeletonTest test` 绿；输出 `Tests run: 1, Failures: 0` |
| 失败路由 | 回 §3 候选 D（本地 KRaft 进程）或改 §1 架构 |
| 票号 | W0 |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D1 切片栈 | 用户提供真实 Java 仓库 | 新 ADR，迁移证据脚本 |
| D5 扩展 test-evidence | 声明格式需要独立子命令 | 新 change 改 AGENTS + 运行时副本 |
| D4 性能口径 | 接入真实 HTTP 服务 | 新 change 做服务端基准 |

## 12. Landing Order

1. W0：嵌入式 Kafka + H2 端到端跑通
2. T01：契约与持久化（幂等表、版本守卫）
3. T02：消费者（唯一写入口）
4. T03：故障用例（重复/乱序/重启/回滚/多消费者）
5. T04：Java 定向变异
6. T05：CodeGraph 取证与影响面对账
7. T06：意图评测资产与 runner
8. T07：已知漏问复测
9. T08：声明对账与归档勘误
10. T09：100k 基准与性能用例
11. T10：校验器增强、自证与最终运行

## 13. 质量属性覆盖自查

- [x] 每个高优先级 QAS 有机制与 fitness check
- [x] 每个难回退决策至少两个候选
- [x] 每个候选有可逆性与改选触发
- [x] 失败模式覆盖超时/重试/幂等/部分失败
- [x] 跨 seam change 有 W0
- [x] §0 S1–S5 无 stale 带入 G2
- [x] §14 主路径逻辑流已填

**DEEPENING（design-it-twice）加深 N/A**：本 change 的模块边界已由契约与 seam 表固定，无「深模块接口重设计」候选；架构加深议题不适用，触发条件 = 出现接口替换或 seam 重划时另开 change。

## 14. 主路径逻辑流（逐步）

| 步 | 输入 | 处理 / 不变量 | 输出 | 失败分支 |
|----|------|----------------|------|----------|
| 1 | Kafka 事件 {eventId, orderId, status, version} | 校验字段完整；进事务 | 待处理 | 反序列化失败 → 错误处理器重试 3 次后跳过并记错误日志；无审计/DLQ（planned，见 claims-ledger） |
| 2 | 同上 | 行锁后查 processed_events 是否已存在；应用分支的 marker 最后写（stale 分支先写 marker 再审计） | 首次/重复判定 | 重复 → 跳过并 ack |
| 3 | 首次事件 | 读取当前 version；`incoming <= current` 则拒绝 | 应用或拒绝 | 乱序 → 审计 rejected + ack |
| 4 | 应用事件 | 先记 delivery_log（每次投递）；更新 orders；追加 success 审计；写幂等标记 | 最终状态 | 异常 → 事务回滚 → 不 ack → 重投 |
| 5 | 测试断言（仓储读回） | 只读 orders | 状态记录 | 不存在 → 空 |

## 15. 设计期探针（可选）

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| H2 文件库跨 context | `mvn -B -Dtest=RestartRecoveryTest test` | 状态保留 | 回 §8 改内存库并降级声明 |
| 嵌入式 broker | `mvn -B -Dtest=WalkingSkeletonTest test` | 1 test OK | 回 §3 候选 D |
| CodeGraph Java 索引 | `codegraph init examples/java-order-service -y` | 索引出 Java 符号 | 记 blocked，降级兜底命令 |
