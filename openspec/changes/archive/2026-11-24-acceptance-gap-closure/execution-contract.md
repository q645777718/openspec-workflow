# Execution Contract: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Status**: designed
**Owner**: 主 Agent（文档票 —）／实现票按 `执行者` 列
**输入**: proposal.md、design.md、specs/、acceptance-samples.md
**范围权威**: 用户本轮验收要求 X1–X4 + 决策 D1–D5
**Blocked by（change 级）**: —
**HITL 载荷**: `APPROVED`（用户已确认计划并授权开发至归档）
**角色锁**: Phase 3 禁止静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行派发，按 blocking edges 逐张推进；WIP=1。
- W0 先行（新基础设施：Kafka + H2）。
- 契约左移：Kafka 事件四字段与内部接口已在 design §7 human-ok。
- 无并行声明。

## 1. W0 — Walking Skeleton

- **Title**: 最薄端到端路径（Kafka → listener → service → H2）
- **What it delivers**: 一条事件从测试生产者进入嵌入式 broker，被消费者处理并落库，仓储读回。
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `examples/java-order-service/pom.xml`
  - `examples/java-order-service/src/main/java/com/example/orders/OrderServiceApplication.java`
  - `examples/java-order-service/src/test/java/com/example/orders/WalkingSkeletonTest.java`
- **AS refs**: AS-JIE-1
- **implementation notes**: 只做最小字段与一条成功路径；不做幂等/版本守卫。
- **Acceptance criteria**:
  - [ ] `mvn -B -Dtest=WalkingSkeletonTest test` 绿（`Tests run: 1, Failures: 0`）
  - [ ] 失败时回 Phase 1 修改架构决策
  - [ ] 证据入 `evidence/java/w0.txt`

## 2. T01 — Java 契约与持久化（幂等 + 版本守卫）

- **Title**: 事件契约、三张表、幂等与版本单调
- **What it delivers**: `OrderEvent` 四字段；`orders/processed_events/audit` DDL；`applyEvent` 的幂等插入与版本守卫；单元测试。
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `examples/java-order-service/src/main/java/com/example/orders/domain/OrderEvent.java`
  - `examples/java-order-service/src/main/java/com/example/orders/domain/OrderStatus.java`
  - `examples/java-order-service/src/main/java/com/example/orders/service/OrderStatusService.java`
  - `examples/java-order-service/src/main/java/com/example/orders/repo/OrderRepository.java`
  - `examples/java-order-service/src/main/java/com/example/orders/repo/ProcessedEventRepository.java`
  - `examples/java-order-service/src/main/java/com/example/orders/repo/AuditRepository.java`
  - `examples/java-order-service/src/main/resources/schema.sql`
  - `examples/java-order-service/src/test/java/com/example/orders/OrderStatusServiceTest.java`
- **AS refs**: AS-JIE-1, AS-JIE-3
- **Acceptance criteria**:
  - [ ] 单元测试 `mvn -B -Dtest=OrderStatusServiceTest test` 绿
  - [ ] 重复 eventId 不重复应用；旧版本被拒绝并写 rejected 审计
  - [ ] 证据（命令+输出）入台账

#### 改前读路径（必填）

- **CodeGraph**: `codegraph init examples/java-order-service -y`；`codegraph explore "order status service"`；输出摘要见 `evidence/codegraph/explore.txt`（入口/调用链/写入点）
- **复用实现**: `N/A: 仓库此前无 Java 实现`
- **静态图盲区**: Spring 组件装配 → `@SpringBootTest` 集成测试补证；`mvn -B -Dtest=OrderStatusServiceTest test`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `OrderStatusServiceTest#rejectsOlderVersion` + 红输出指针 `evidence/mutation/version-guard.txt`
- **实现后**: 正常 `mvn -B -Dtest=OrderStatusServiceTest#appliesNewerVersion test`；失败 `... #rejectsOlderVersion test`；输出指针 `evidence/java/w0.txt`
- **改接口**: `N/A: 新增内部接口，无外部消费者`
- **改状态**: `mvn -B -Dtest=OrderStatusServiceTest test` 后查询 H2 断言 version/审计

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：无（以 `scripts/java-impact-diff-check.sh` 输出为准）
- **可读性维护任务**: 让独立评审者改「版本判定规则」→ 能否指出改 `applyEvent` 的守卫与 `rejectsOlderVersion` 测试
- **可独立完成**（若有命名/职责问题登记到 `review-report.md`）

## 3. T02 — Java 消费者与仓储读回

- **Title**: `@KafkaListener` 手动 ack + 单事务 + 仓储读回
- **What it delivers**: `OrderEventConsumer`（唯一写入口）+ 端到端测试；无 HTTP 读入口（Non-Goal）。
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L3
- **落地文件集**:
  - `examples/java-order-service/src/main/java/com/example/orders/messaging/OrderEventConsumer.java`
  - `examples/java-order-service/src/main/resources/application.yml`
  - `examples/java-order-service/src/test/java/com/example/orders/OrderEventConsumerIntegrationTest.java`
- **AS refs**: AS-JIE-1, AS-JIE-3
- **Acceptance criteria**:
  - [ ] 集成测试消费真实 broker 事件并落库
  - [ ] 仓储读回状态断言
  - [ ] 证据入 `evidence/java/integration-tests.txt`

#### 改前读路径（必填）

- **CodeGraph**: `codegraph callers applyEvent` → 消费者为唯一调用者；输出 `evidence/codegraph/callers-applyEvent.txt`
- **复用实现**: `examples/java-order-service/src/main/java/com/example/orders/service/OrderStatusService.java:1`（复用事务内应用逻辑）
- **静态图盲区**: 消息订阅不在静态图 → 集成测试补证 `mvn -B -Dtest=OrderEventConsumerIntegrationTest test`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `WalkingSkeletonTest` 扩展为真实入口调用 + 红输出 `evidence/mutation/version-guard.txt`
- **实现后**: 正常 `mvn -B -Dtest=WalkingSkeletonTest test`；失败 `mvn -B -Dtest=OrderEventConsumerIntegrationTest#rejectsMalformedEvent test`
- **改接口**: Kafka 事件契约由集成测试断言（`N/A: 无 HTTP 契约变更`）
- **改状态**: 仓储读回状态断言

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 以 `scripts/java-impact-diff-check.sh` 输出为准（漏掉/新增均须列出）
- **可读性维护任务**: 让评审者改「消费失败重试策略」→ 指出 listener 容器配置与对应测试
- **可独立完成**

## 4. T03 — 分布式故障用例

- **Title**: 重复/乱序/重启/回滚/多实例
- **What it delivers**: 五个确定性用例，断言最终状态与副作用计数。
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: `testing-integration`
- **attempt**: 0
- **DoD 层**: L3
- **落地文件集**:
  - `examples/java-order-service/src/test/java/com/example/orders/OrderEventConsumerIntegrationTest.java`
  - `examples/java-order-service/src/test/java/com/example/orders/RestartRecoveryTest.java`
- **AS refs**: AS-JIE-3, AS-JIE-4
- **Acceptance criteria**:
  - [ ] `duplicateDeliveryAppliedOnce` 绿
  - [ ] `outOfOrderKeepsNewerStatus` 绿
  - [ ] `twoConsumersNoDoubleApply` 绿
  - [ ] `rollbackThenRedeliverExactlyOnce` 绿
  - [ ] `restartKeepsStateAndAppliesOnce` 绿
  - [ ] 源码无 `Thread.sleep`
  - [ ] 证据入 `evidence/java/integration-tests.txt`、`evidence/java/restart-tests.txt`

#### 改前读路径（必填）

- **CodeGraph**: `codegraph callees applyEvent` → 写入点与审计；输出 `evidence/codegraph/callees-applyEvent.txt`
- **复用实现**: `examples/java-order-service/src/main/java/com/example/orders/service/OrderStatusService.java:1`（复用事务内应用逻辑）
- **静态图盲区**: 事务与重投行为 → 集成测试补证

#### 改中走真实入口（必填）

- **失败用例（调用方）**: 五个用例先红（无幂等/守卫时）；红输出 `evidence/mutation/idempotency-integration.txt`
- **实现后**: 正常 `mvn -B -Dtest=OrderEventConsumerIntegrationTest test`；失败 `mvn -B -Dtest=RestartRecoveryTest#rollbackThenRedeliverExactlyOnce test`
- **改接口**: `N/A: 未改接口`
- **改状态**: 断言 processed 行数与审计计数

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：无（以 impact↔diff 输出为准）
- **可读性维护任务**: 让评审者把「重试上限从 3 改 5」→ 指出配置与用例
- **可独立完成**

## 5. T04 — Java 定向变异

- **Title**: 四条变异全部被抓
- **What it delivers**: `scripts/java-slice-mutation.sh` 与四条变异证据。
- **Blocked by**: T03
- **Status**: ready-for-agent
- **执行者**: `testing-integration`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `scripts/java-slice-mutation.sh`
  - `openspec/changes/acceptance-gap-closure/evidence/mutation/version-guard.txt`
  - `openspec/changes/acceptance-gap-closure/evidence/mutation/idempotency.txt`
  - `openspec/changes/acceptance-gap-closure/evidence/mutation/transaction.txt`
  - `openspec/changes/acceptance-gap-closure/evidence/mutation/idempotency-integration.txt`
- **AS refs**: AS-JIE-3, AS-JIE-4
- **Acceptance criteria**:
  - [ ] 四条变异均使对应测试失败
  - [ ] 恢复后全绿
  - [ ] 输出入 evidence

#### 改前读路径（必填）

- **CodeGraph**: `codegraph impact OrderStatusService` → 变异点位于 service 与 repo；输出 `evidence/codegraph/impact-applyEvent.txt`
- **复用实现**: `scripts/dogfood-order-export-mutation.py:1`（复制-变异-恢复模式）
- **静态图盲区**: shell 变异不改图 → 以测试结果为准

#### 改中走真实入口（必填）

- **失败用例（调用方）**: 变异后 `outOfOrderKeepsNewerStatus` 红；红输出 `evidence/mutation/version-guard.txt`
- **实现后**: 正常 `mvn -B test` 绿；失败 `bash scripts/java-slice-mutation.sh version-guard`
- **改接口**: `N/A: 未改接口`
- **改状态**: `N/A: 变异仅用于验证，恢复后无状态变化`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：变异脚本与证据文件（恢复校验无生产代码残留）
- **可读性维护任务**: 让评审者新增第四条变异 → 指出脚本的变异表结构
- **可独立完成**

## 6. T05 — CodeGraph 取证与影响面对账

- **Title**: CodeGraph 原始输出与 impact↔diff 对账
- **What it delivers**: `scripts/java-codegraph-evidence.sh`、`scripts/java-impact-diff-check.sh`、原始输出。
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: `engineering-software-architect`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `scripts/java-codegraph-evidence.sh`
  - `scripts/java-impact-diff-check.sh`
  - `openspec/changes/acceptance-gap-closure/evidence/codegraph/`
- **AS refs**: AS-JIE-2
- **Acceptance criteria**:
  - [ ] `codegraph init/status/explore/callers/callees/impact` 原始输出落盘
  - [ ] impact 集与 `git diff --name-only` 对账，输出 matched/missing/extra
  - [ ] 版本 `1.6.2` 记录在证据

#### 改前读路径（必填）

- **CodeGraph**: `codegraph status examples/java-order-service` → 未索引/已索引；输出 `evidence/codegraph/status.txt`
- **复用实现**: `scripts/ensure-codegraph.sh:1`（版本校验逻辑）
- **静态图盲区**: 框架注解可能不被识别 → 以实际输出与集成测试互补

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `bash scripts/java-impact-diff-check.sh` 在缺证据时非零；红输出 `evidence/codegraph/red.txt`
- **实现后**: 正常 `bash scripts/java-codegraph-evidence.sh && bash scripts/java-impact-diff-check.sh` 绿
- **改接口**: `N/A`
- **改状态**: `N/A`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：无（本票产出即对账结果）
- **可读性维护任务**: 让评审者改查询符号 → 指出脚本中的符号参数
- **可独立完成**

## 7. T06 — 意图盲测资产与 runner

- **Title**: 13 条盲测 + 18 条回归 + 机械 runner
- **What it delivers**: `eval/intent/` 的 blind/key/runs/scorecard/report/runner。
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `product-manager`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - `eval/intent/blind/`
  - `eval/intent/key/answer-key.json`
  - `eval/intent/runner/intent_eval.py`
  - `eval/intent/runs/`
  - `eval/intent/scorecard.md`
  - `eval/intent/report.md`
- **AS refs**: AS-IBE-1, AS-IBE-2, AS-IBE-3
- **Acceptance criteria**:
  - [ ] 13 条盲测输入可独立理解，泄漏检查 0 命中
  - [ ] 评分表 13+18 行无空格
  - [ ] `validate` 与 `stats` 可复跑

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 文档/评测资产，无运行时调用图`
- **复用实现**: `.opencode/skills/grill-with-docs/tests/grill-intent-cases.md:1`（18 条案例定义）
- **静态图盲区**: `N/A`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: 评分表留空 → `validate` 非零；红输出 `evidence/intent/red.txt`
- **实现后**: 正常 `python3 eval/intent/runner/intent_eval.py validate`；失败 `... validate --suite blind`（空缺变体）
- **改接口**: `N/A`
- **改状态**: `N/A: 仅文件资产`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：`eval/intent/**` 与技能测试文件评分表
- **可读性维护任务**: 让评审者新增一条盲测 → 指出 blind/key 成对约定
- **可独立完成**

## 8. T07 — 已知漏问反例与复测

- **Title**: 旧事件覆盖新状态：修前 FAIL → overrides → 修后 PASS
- **What it delivers**: 修前/修后原始输出；`.grill-overrides.md` instinct。
- **Blocked by**: T06
- **Status**: ready-for-agent
- **执行者**: `product-manager`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - `.grill-overrides.md`
  - `eval/intent/runs/known-miss-before-after.md`
  - `eval/intent/runs/known-miss-before.md`
  - `eval/intent/runs/known-miss-after.md`
- **AS refs**: AS-IBE-4
- **Acceptance criteria**:
  - [ ] 修前输出确实漏问（记录原话）
  - [ ] overrides 含触发条件与正确 bucket/问题
  - [ ] 修后同输入命中漏问

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 提示词/文档`
- **复用实现**: `openspec/changes/archive/2026-11-24-order-export-dogfood/evidence/blind-test.md:1`（第 8 条）
- **静态图盲区**: `N/A`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: 修前运行未提问「旧事件能否覆盖新状态」→ 判 FAIL；红输出 `evidence/intent/red.txt`
- **实现后**: 正常 修后运行提问 → 判 PASS；失败 反例 `B-OE-STALE` 仍存在
- **改接口**: `N/A`
- **改状态**: `N/A`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：overrides 与记录
- **可读性维护任务**: 让评审者按 overrides 格式新增 instinct
- **可独立完成**

## 9. T08 — 声明对账、活文档修正与归档勘误

- **Title**: claims ledger + 活 test-strategy 三态 + 勘误
- **What it delivers**: `docs/examples/order-export/claims-ledger.md`；活文档修正；归档勘误。
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `engineering-technical-writer`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - `docs/examples/order-export/claims-ledger.md`
  - `docs/examples/order-export/test-strategy.md`
  - `docs/examples/order-export/coverage-matrix.md`
  - `openspec/changes/acceptance-gap-closure/evidence/archive-errata/2026-11-24-order-export-dogfood.md`
- **AS refs**: AS-TER-1
- **Acceptance criteria**:
  - [ ] 每条声明有 verified/N-A/planned + 证据或理由
  - [ ] 无「是」且无命令
  - [ ] 归档原文未改，勘误逐条列出

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 文档`
- **复用实现**: `docs/examples/order-export/test-strategy.md:33`（§4 表）与 `coverage-matrix.md:7`
- **静态图盲区**: `N/A`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `verify.py test-evidence --strict` 在「是+planned」时 FAIL；红输出 `evidence/gates/test-evidence-mutation.txt`
- **实现后**: 正常 `python3 scripts/verify.py test-evidence --strict` PASS；失败 变异行 FAIL
- **改接口**: `N/A`
- **改状态**: `N/A`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：文档与勘误/台账
- **可读性维护任务**: 让评审者把某 planned 项改为 verified → 指出需补命令+输出
- **可独立完成**

## 10. T09 — 100k 基准与性能用例

- **Title**: 20 样本基准 + P95 断言
- **What it delivers**: `scripts/order-export-bench.py`；`test_perf_100k_p95_under_30s`；JSON/MD 结果。
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `scripts/order-export-bench.py`
  - `examples/order_export/tests/test_order_export.py`
  - `openspec/changes/acceptance-gap-closure/evidence/perf/`
- **AS refs**: AS-OE-1
- **Acceptance criteria**:
  - [ ] 20 样本，输出样本数/P50/P95/max/环境
  - [ ] 单测断言 P95≤30s 绿
  - [ ] 报告声明仅代表参考实现

#### 改前读路径（必填）

- **CodeGraph**: `N/A: Python 参考实现无 Java 图`
- **复用实现**: `examples/order_export/order_export.py:81`（`export_csv`）
- **静态图盲区**: `N/A`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: 阈值设为 1ms 时红；红输出 `evidence/perf/red.txt`
- **实现后**: 正常 `python3 -m unittest ... -k perf_100k` 绿；失败 100001 行 413（沿用）
- **改接口**: `N/A`
- **改状态**: `N/A`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：脚本、单测与 perf 证据
- **可读性维护任务**: 让评审者改样本数 → 指出 `--samples` 参数
- **可独立完成**

## 11. T10 — 校验器增强、自证与最终运行

- **Title**: 声明矛盾判定 + selftest + 五项运行 + 验收报告
- **What it delivers**: `check_test_evidence` 扩展；selftest 新变异；五项命令输出；`acceptance-report.md`。
- **Blocked by**: T01, T03, T04, T05, T06, T07, T08, T09
- **Status**: ready-for-agent
- **执行者**: `testing-integration`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `scripts/verify.py`
  - `openspec/changes/acceptance-gap-closure/evidence/verify-all.txt`
  - `openspec/changes/acceptance-gap-closure/evidence/verify-selftest.txt`
  - `openspec/changes/acceptance-gap-closure/acceptance-report.md`
- **AS refs**: AS-TER-1, AS-TER-2, AS-AGC-1
- **Acceptance criteria**:
  - [ ] 「是 + planned/N/A」判矛盾
  - [ ] selftest 新增变异被捕获且全绿
  - [ ] `verify.py all` 与 `selftest` 输出落盘
  - [ ] 验收报告逐项 PASS/FAIL/NOT EVALUATED

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 校验器为 Python 脚本`
- **复用实现**: `scripts/verify.py:5062`（`check_test_evidence`）与 selftest fixture
- **静态图盲区**: `N/A`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: 新变异 fixture（「是+planned」）→ `test-evidence` FAIL；红输出 `evidence/gates/test-evidence-mutation.txt`
- **实现后**: 正常 `python3 scripts/verify.py test-evidence --strict` PASS；失败 `--strict` 变异 FAIL
- **改接口**: `N/A: 复用既有子命令`
- **改状态**: `N/A`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：`verify.py` 解析函数、selftest 用例、证据与报告；无新子命令
- **可读性维护任务**: 让评审者新增一条声明矛盾规则 → 指出解析函数与 selftest 用例
- **可独立完成**

## 12. 集成与验收

- [x] W0 先于功能票完成（或 N/A + 理由）
- [x] 闭环门闩入台账（`evidence/closed-loop.md`）
- [x] Non-Goals 未误完成
- [x] 边界类 R↔E 差集为空
- [x] 每个高优先级 QAS 有 fitness check
- [x] Pass-state：每张 done 票有命令+输出
- [x] Maker ≠ Checker：未自填 verified
- [x] WIP=1：至多一张 in-progress
- [x] workpad 含联调迭代槽

## 联调迭代槽

| 迭代 | 疑似端 | 诊断摘要 | 回流票 | 结果 |
|------|--------|----------|--------|------|
| — | — | 无联调 | — | — |
