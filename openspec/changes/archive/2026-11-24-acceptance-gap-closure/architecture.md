# Architecture: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Owner**: `engineering-software-architect`
**范围权威**: `proposal.md` / `design.md` / ADR-0007

## 1. Context / Container（C4）

```text
[测试生产者] → [嵌入式 Kafka broker] → [OrderEventConsumer] → [OrderStatusService]
                                                              → [OrderRepository / ProcessedEventRepository / AuditRepository] → [H2 file DB]
[评审人] → [eval/intent runner] → [blind inputs + answer key]
[维护者] → [verify.py] → [evidence/*]
```

## 2. 关键路径时序

```text
Producer → Kafka → Consumer(record delivery_log, manual ack)
  → tx begin
    → select orders ... FOR UPDATE
    → if processed_events exists(event_id) → DUPLICATE (commit, ack)
    → if incoming <= current → try insert marker; audit(rejected); commit; ack
    → else update orders ; audit(applied) ; interceptor hook ; insert marker ; commit; ack
  → tx rollback on exception → no ack → redeliver
```

降级路径：broker 不可用 → 消费者重连（测试内不模拟）；H2 写失败 → 事务回滚、重投。

## 3. 数据所有权与一致性边界

`orders` 的状态写权威在 `OrderStatusService`（只由 Kafka 消费者触发）；`processed_events` 只由消费者写；`audit` 只追加；`delivery_log` 是投递哨兵（测试/可观测），不参与业务判定、无生产保留策略。跨边界一致性模型 = 单库单事务（强一致）；无跨服务双写。

## 4. 失败模式与降级

| 失败 | 检测 | 降级 | 用户可见后果 | 恢复 |
|------|------|------|--------------|------|
| 重复投递 | processed 主键冲突 | 跳过 | 无重复副作用 | 自动 |
| 乱序 | 版本守卫 | 拒绝 + 审计 | 状态不回退 | 自动 |
| 处理中崩溃 | 事务回滚 + 未 ack | 重投 | 无部分写入 | 自动 |
| broker 重启 | 消费者重连 | 暂缓消费 | 延迟 | 自动 |

## 5. 安全：信任边界、STRIDE、数据分级、PII/保留/驻留

- **信任边界**: 测试内 broker 与 DB 均为本机；无外部网络。
- **STRIDE**: 篡改事件 → 版本守卫；重放 → eventId 幂等；无认证（示例范围声明）。
- **数据分级**: 示例数据为合成订单号，无 PII。
- **PII/保留/驻留**: 无 PII。

## 6. 容量与性能预算

- 100k 行 CSV 参考实现基准：20 样本，P95 ≤ 30s（实测远低）。
- Java 集成测试：单类 < 60s（嵌入式 broker 启动约 5–10s）。
- 无生产容量承诺。

## 7. 可观测性：日志/指标/追踪/关联 ID、SLI/SLO、告警、runbook

- **日志/指标/追踪/关联 ID**: 审计表记录 eventId/orderId/action；测试断言计数。
- **SLI/SLO**: 无生产 SLO（示例）。
- **告警**: 无。
- **runbook**: 无独立 runbook。

## 8. API/事件生命周期：版本、弃用、schema 演进

Kafka 事件 schema 固定四字段；版本策略：新增字段向后兼容，破坏性变更需新 topic。无 HTTP API 契约（Non-Goal）。

## 9. 迁移/回填/回滚

N/A: 测试库每次新建，无迁移。

## 10. 证据链接（spike、benchmark、CodeGraph）

| 证据类型 | 链接或命令 | 结论摘要 |
|----------|------------|----------|
| spike | `mvn -B -Dtest=WalkingSkeletonTest test` | `Tests run: 1, Failures: 0`（`evidence/java/w0.txt`） |
| benchmark | `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/acceptance-gap-closure/evidence/perf/order-export-100k.json` | 见 `evidence/perf/`（任务 3） |
| CodeGraph | `codegraph init/explore/callers/impact` | 1.6.2；20 files / 274 nodes / 379 edges；原始输出入 `evidence/codegraph/` |
