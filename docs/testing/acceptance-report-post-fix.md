# 验收复跑报告：B01/B11 通用守卫 + Kafka 多实例 + 本地证据

**日期**: 2026-11-22
**基线**: `master` @ `c976582`（`acceptance-gap-closure` 归档后）
**实现提交**: `d3c88d3`
**范围**: 修复上次验收中 B01/B11 的规则与模型缺口；补齐本机 Kafka 多实例/重平衡测试；复跑 Java/Kafka/CodeGraph 并保存原始输出。**未**重跑生产规模、真实 HTTP、独立模型评审。

---

## 1. 结论摘要

| 问题 | 本次结果 | 性质 |
|------|----------|------|
| B01 资产/索引决策缺口 | 通用模板 + 扫描器 + 11 条正反例测试；生产盲测 B01 PASS | **已修复（规则测试 + 模型生产 run）** |
| B11 阶段产物/哈希/严重度/覆盖 | 通用模板 + 扫描器覆盖五项维度；生产盲测 B11 PASS | **规则已实现；生产 pass 依赖既有 override，通用提示词单独仍 FAIL（见 §4）** |
| Kafka 多消费者/重平衡 | 新增 2 个测试类；13 个 Java 测试全绿 | **已补本地自动化** |
| 独立 JVM 崩溃 / 网络分区 / DLQ | 无对应工具或实现 | **NOT EVALUATED / 未实现**（不冒充覆盖） |
| 盲测 13 条 | 生产提示词 13/13；仅通用提示词 11/13；泄漏 0 | **isolation=degraded**，不构成模型能力认证 |
| `verify.py all` | PASS=18 FAIL=0 SKIP=21，EXIT 2；业务门禁 NOT EVALUATED | **与基线一致，未放宽** |

---

## 2. 修改文件及其目的

| 文件 | 目的 |
|------|------|
| `templates/intent-decision-gap.md` | Phase 0 通用决策缺口模板：资产/索引五维（版本来源、初始化可复现、增量失效、迁移兼容、降级）与阶段产物五维（归属、被审集合与哈希、跨阶段污染、严重度、覆盖证据）；事实先查仓库，风险/未决决策/fatal 分开 |
| `eval/intent/runner/decision_gap_guard.py` | 确定性扫描/审计器：`scan` 判断是否命中资产/阶段信号；`audit` 检查输出是否覆盖适用维度；无案例答案硬编码 |
| `tests/test_intent_decision_guard.py` | 11 条正反例：适用需求识别五维、充分输出 covered、只问“有哪些维度”判 gap、无关 UI 需求 not_applicable、CLI 退出码 |
| `.opencode/agents/product-manager.md` | Phase 0 增加“决策缺口扫描（必做）”，接入模板与守卫 |
| `eval/intent/runner/intent_eval.py` | `prepare` 注入通用维度，要求输出 `已核对：…` 逐项覆盖或 N/A，再给唯一问题 |
| `eval/intent/README.md` | 记录通用规则实现、CLI 与“规则测试 ≠ 模型盲测”纪律 |
| `examples/java-order-service/src/test/java/com/example/orders/TestConsumerContext.java` | 在同一 JVM 内启动独立 Spring 消费者上下文（同 group、独立 H2 文件） |
| `.../MultiConsumerInstanceTest.java` | 两个消费者实例、两分区、同 group；同一 event 投两分区，断言业务只应用一次、状态/版本正确、`processed_events` 一条 |
| `.../RebalanceContinuationTest.java` | 两实例消费两分区；关闭一个实例触发 rebalance；断言剩余实例继续消费、提交位点推进、重复事件不二次应用 |
| `.../TestKafka.java` | 新增 `committedOffset(...)`：用 AdminClient 读 consumer group 提交位点 |
| `scripts/java-kafka-local.sh` | 本机一键入口：打印 Java/Maven 版本，跑 `mvn -B test`，汇总 surefire，列 NOT EVALUATED 边界 |
| `docs/testing/java-kafka-local.md` | 测试矩阵、前置条件、超时/清理、覆盖与明确边界 |
| `tests/test_acceptance_gap_closure.py` | 归档后影响面对账改用变更基线 `54a890f`，避免 `master...HEAD` 空 diff 导致假失败；断言强度不变 |
| `eval/intent/{report.md,scorecard.md,runs/*,manifest.json}` | 本次盲测原始输出、评分、模型/提示词哈希/revision、消融记录 |
| `docs/testing/evidence/**` | 本次 Java/Kafka/CodeGraph/验证矩阵的原始输出 |

**未改**：`scripts/verify.py` 的既有检查、`selftest` 样本、评分规则、归档 change 的只读证据。

---

## 3. 实际运行的命令与结果

| # | 命令 | 退出码 | 结果 | 原始输出 |
|---|------|--------|------|----------|
| 1 | `python3 scripts/verify.py all` | **2** | `PASS=18 FAIL=0 SKIP=21`；产物段 pass；业务段 `NOT EVALUATED（0 项适用；21 项 SKIP）` | `docs/testing/evidence/verification-post/verify-all.log` |
| 2 | `python3 scripts/verify.py selftest` | **0** | 98 条坏样本断言全部被抓住 | `.../selftest.log` |
| 3 | `python3 eval/intent/runner/intent_eval.py check-leakage` | **0** | 13 个盲测输入，命中 0 | `.../check-leakage-post.log` |
| 4 | `... validate --suite blind` | **0** | 13/13 PASS；漏检 0；无依据新增 0；可自答 0 | `.../validate-blind-post.log` |
| 5 | `... validate --suite legacy` | **0** | 18/18 PASS（非盲测） | `.../validate-legacy.log` |
| 6 | `python3 -m unittest discover -s tests -v` | **0** | 26 tests OK（基线 15 + 新增守卫 11） | `.../unittest-all.log` |
| 7 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -v` | **0** | 20 tests OK | `.../unittest-order-export.log` |
| 8 | `PYTHONPATH=examples/order_export python3 scripts/dogfood-order-export-mutation.py` | **0** | 指定用例变红，`MUTATION CAUGHT` | `.../order-export-mutation.log` |
| 9 | `bash scripts/java-kafka-local.sh` | **0** | 13 tests，0 failures / 0 errors / 0 skipped | `docs/testing/evidence/java-kafka-local/entry-script.log` |
| 10 | `cd examples/java-order-service && mvn -B test` | **0** | BUILD SUCCESS；同上 13 tests | `.../mvn-test.log`、`surefire-summary.txt` |
| 11 | `bash scripts/java-impact-diff-check.sh 54a890f` | **0** | impact−diff 为空；pre-existing 缺失为空；`IMPACT-DIFF CHECK: PASS` | 本次运行输出见 §3.1 |
| 12 | `codegraph init/status/explore/callers/callees/impact`（1.6.2） | **0** | init/status/explore/callers/callees/impact 原始输出入库 | `docs/testing/evidence/codegraph-local/` |

### 3.1 影响面对账（归档基线复跑）

```text
impact files:
  src/main/java/com/example/orders/messaging/OrderEventConsumer.java
  src/main/java/com/example/orders/service/OrderStatusService.java
  src/test/java/com/example/orders/OrderStatusServiceTest.java
diff files: 21
impact - diff (must be empty):
  <empty>
pre-existing modified files absent from impact: <empty>
IMPACT-DIFF CHECK: PASS
```

---

## 4. 规则正反例测试结果

| 测试 | 数量 | 结果 |
|------|------|------|
| 决策缺口守卫正反例 | 11 | **11/11 OK** |
| 既有元测试 + 新守卫，全仓 `unittest` | 26 | **26/26 OK** |

守卫测试覆盖：

- 资产/索引需求 → 命中五个资产维度；
- 资产充分输出 → `covered`，无缺口；
- 资产只问“覆盖哪些栏位” → `gap`，缺版本/增量/迁移；
- 无关 UI 文案需求 → `not_applicable`，不机械追问；
- 阶段产物需求 → 命中五个阶段维度；
- 阶段充分输出 → `covered`；
- 阶段只问“画像维度有哪些” → `gap`，缺归属/被审集合/污染/严重度；
- 维度均带事实来源，`kind ∈ {decision, risk, fatal_candidate}`，**没有** `fatal` 一键升级；
- 模板不含 B01–B13 编号；
- CLI `scan`/`audit` 退出码正确（covered 0，gap 2）。

**规则测试不冒充模型盲测**：上述 11/11 只证明守卫的判定逻辑，不证明任何模型在盲测中通过。

---

## 5. 盲测 13 条结果

### 5.1 生产提示词 run

- 模型：`deepseek-flash` 独立上下文 subagent；只允许读 `prepare v2` 与仓内既有 `.grill-overrides.md`；未提供答案键/评分表/历史 runs。
- 评分：主 agent 读取答案键；`isolation=degraded`（同模型家族、评分同源）。
- 结果：**13/13 PASS**，漏检 0，无依据新增 0，可自答 0，答案泄漏 0。
- 原始输出：`eval/intent/runs/B01.md … B13.md`；manifest `model` / `prompt_sha256=6d6e…` / `revision=d3c88d3`。

### 5.2 消融：仅通用提示词（不加载 override）

- 结果：**11/13**；**B11、B13 FAIL**。
- B11 只问“需求类型用封闭枚举还是开放标签”，未问 G2/G3 分文件与 REQ 覆盖；B13 只问权限脱敏，未问旧状态覆盖。
- 原始输出：`docs/testing/evidence/verification-post/blind-generic-v3/`。

**必须如实表述**：

- B01 的模型修复可由“仅通用提示词”复现（v3 B01 PASS）；
- B11/B13 的生产 run 通过**引用了仓库既有 `.grill-overrides.md`**，不是本次新增通用规则的单独功劳；
- 若要求“通用规则单独让 B11/B13 模型盲测通过”，**当前未达成**，剩余为后续 change。

---

## 6. Kafka / 分布式覆盖

| 能力 | 测试 | 断言的是业务结果，不只是回调 |
|------|------|------------------------------|
| 重复投递（同 event） | `OrderStatusServiceTest.duplicateEventIdIsNotAppliedTwice`、`OrderEventConsumerIntegrationTest.duplicateDeliveryAppliedOnce` | 状态只变一次、audit applied=1、`processed_events`=1 |
| 乱序/旧版本 | `OrderStatusServiceTest.appliesNewerVersion/rejectsOlderVersion`、`OrderEventConsumerIntegrationTest.outOfOrderKeepsNewerStatus` | 旧 version 不覆盖新状态 |
| 多消费者实例（同 group） | `MultiConsumerInstanceTest.twoIndependentConsumerInstancesApplyOnce` | 同 event 投两个分区，业务只应用一次；状态 PAID/version 2；processed=1 |
| 重平衡后继续 | `RebalanceContinuationTest.rebalanceKeepsProcessingAndOffsets` | 关闭一个实例后，剩余实例继续消费；两分区提交位点推进；重复 event 不二次应用 |
| 畸形事件/重试耗尽 | `OrderEventConsumerIntegrationTest.malformedEventDoesNotCorruptState` | 重试耗尽后状态不被污染（`FixedBackOff(0,3)`） |
| 事务回滚 + 重投 | `RestartRecoveryTest.rollbackThenRedeliverExactlyOnce` | 失败回滚后重投，最终 exactly-once 效果 |
| Spring Context 重启 | `RestartRecoveryTest.restartKeepsStateAndAppliesOnce` | 状态保留、重投不二次应用 |
| 端到端最小路径 | `WalkingSkeletonTest.eventReachesDatabase` | 事件到达数据库 |

**中间件**：`@EmbeddedKafka`（spring-kafka-test）+ H2 文件库；不需要 Docker，测试超时由 Awaitility 默认 10s 边界控制；每个测试启动独立 Spring context，结束时关闭。

### 6.1 明确边界（不得据此宣称已覆盖）

- **不是多进程/多主机**：两个消费者是同一 JVM 内独立 Spring context；不是独立 OS 进程。
- **不是 JVM 崩溃**：`RestartRecoveryTest` 重启 Spring context，不是 `kill -9`；独立 JVM 崩溃恢复 **NOT EVALUATED**。
- **无网络分区/代理故障**：本机无 Docker（`docker: not found`），未安装 Toxiproxy；网络断开/分区 **NOT EVALUATED**。
- **无 DLQ**：`DefaultErrorHandler(FixedBackOff(0,3))` 重试 3 次后放弃，没有死信表/死信主题；DLQ 覆盖 **N/A（未实现）**。
- **不是生产规模**：订单导出 100k 基准只代表参考实现，不代表真实服务/BFF 性能。

---

## 7. 资源缺失与 NOT EVALUATED

| 资源/能力 | 状态 | 说明 |
|-----------|------|------|
| Java 21 / Maven 3.9.16 | 可用 | 已跑 13 tests |
| Docker | **不可用** | `docker: not found`；网络故障注入无法执行 |
| CodeGraph 1.6.2 | 可用 | 与 `scripts/codegraph.pin` 一致；已重新 init 并保存输出 |
| 独立 JVM 崩溃工具 | 未使用 | 无进程级 kill/重启脚本；不把 Spring context 重启写成 JVM 崩溃 |
| DLQ | 未实现 | 无死信隔离表/主题；不写“已覆盖” |
| 独立模型/独立评分 | **不可用** | 同模型家族、评分同源；`isolation=degraded` |
| 活动 change | 无 | `verify.py all` 业务门禁 **NOT EVALUATED**，不是 PASS |

---

## 8. PASS / FAIL / SKIP / NOT EVALUATED 分离

| 类别 | 数量/对象 | 结论 |
|------|-----------|------|
| **PASS** | `verify.py all` 产物段 18；Java 13；仓库 unittest 26；订单导出 20；CodeGraph 6 类命令；影响面对账 | 本次执行范围内通过 |
| **FAIL** | 0 | 本次执行范围内无失败 |
| **SKIP** | `verify.py all` 21 项（无活动 change） | SKIP **不计为**通过 |
| **NOT EVALUATED** | 业务门禁（0 项适用）；独立 JVM 崩溃；网络分区/代理；DLQ（N/A 未实现）；生产规模/真实 HTTP；独立模型评分 | 不冒充覆盖 |

---

## 9. 与基线对比

| 项 | 基线（`c976582`） | 本次（`d3c88d3`） | 变化 |
|----|------------------|------------------|------|
| `verify.py all` | PASS 18 / FAIL 0 / SKIP 21 / EXIT 2 | 同 | 未放宽 |
| 仓库 unittest | 15 OK | **26 OK** | +11 守卫测试 |
| Java 测试 | 11 | **13** | +多实例 +重平衡 |
| Kafka 多实例/重平衡 | 无 | 有（同 JVM、同 group、业务断言） | 新增 |
| 盲测（生产提示词） | 11/13（B01/B11 FAIL） | **13/13** | +2；`isolation=degraded` |
| 盲测（仅通用提示词） | — | 11/13（B11/B13 FAIL） | 消融记录，不冒充 13/13 |
| 订单导出测试/变异 | 20 / 变异抓住 | 20 / 变异抓住 | 保持 |
| CodeGraph 证据 | 归档输出 | 本次重新 init 的本地原始输出 | 未改写历史为“本次通过” |

---

## 10. 剩余失败 / 风险

1. **未达成目标**：仅通用提示词时 B11/B13 仍 FAIL；生产 13/13 依赖既有 `.grill-overrides.md`。若要求通用规则单独覆盖，需后续 change 收紧守卫对“错误 N/A / 只问形状”的判定并补消融测试。
2. **NOT EVALUATED**：独立 JVM 崩溃、网络分区/代理、DLQ、生产规模/真实 HTTP、独立模型盲测评分。
3. **边界**：两个消费者实例同 JVM，不是多进程/多主机；Spring context 重启不是 JVM 崩溃。
4. **归档证据**：本次未修改归档 change 的只读证据；旧盲测 runs 保存在 `eval/intent/runs/archive-pre-decision-gap/` 与 `archive-generic-v1/`。

---

## 11. 复核入口

```bash
python3 scripts/verify.py all
python3 scripts/verify.py selftest
python3 -m unittest discover -s tests -v
python3 eval/intent/runner/intent_eval.py check-leakage
python3 eval/intent/runner/intent_eval.py validate --suite blind
python3 eval/intent/runner/intent_eval.py validate --suite legacy
PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -v
bash scripts/java-kafka-local.sh
bash scripts/java-impact-diff-check.sh 54a890f
python3 eval/intent/runner/decision_gap_guard.py scan --requirement-file <req.txt>
```
