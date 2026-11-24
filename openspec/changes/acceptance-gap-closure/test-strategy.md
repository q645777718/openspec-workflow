# Test Strategy: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Owner**: `testing-integration`
**范围权威**: acceptance-samples / equivalence-inventory / execution-contract

## 1. 风险分层（高/中/低）与依据

| 风险项 | 层级 | 依据 |
|--------|------|------|
| 重复投递导致重复副作用 | 高 | 资金/状态类副作用不可重复 |
| 乱序导致旧状态覆盖新状态 | 高 | 业务状态回退不可接受 |
| 部分写入后崩溃 | 高 | 数据不一致 |
| 声明超出证据（假 verified） | 高 | 门禁结论失真 |
| 盲测评分被格式校验冒充 | 高 | 验收失真 |
| 100k 性能不达标 | 中 | 参考实现指标 |
| 评测资产维护成本 | 低 | 文档/工具 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 高 | L2 + L3 | 真实 broker/DB 与端到端重投 |
| 中 | L2 | 基准与集成 |
| 低 | L1 | 单元与文档形状 |

## 3. 功能测试范围

覆盖：意图评测（IBE）、Java 幂等/乱序/恢复（JIE）、声明对账（TER）、100k 基准（OE）、最终运行（AGC）。
不测：HTTP/OpenAPI 契约、BFF 下载、副本超时、客户端断连（Non-Goals，标 planned/N-A）。

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

| 类别 | 是否适用 | 状态 | 范围与方法 / 证据或理由 |
|------|----------|------|--------------------------|
| 性能（参考实现 100k） | 是 | 已执行 | 20 样本 P95：`python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/acceptance-gap-closure/evidence/perf/order-export-100k.json`；证据 `evidence/perf/order-export-100k.json` |
| 安全（PII / 审计） | 否 | N/A | 本 change 的 Java 切片无 PII/认证面；狗粮样例侧已执行（CL-04，`evidence/dogfood/tests-out.txt`），不并入本 change 范围 |
| a11y | 否 | N/A | 本 change 无界面 |
| 契约（Kafka 事件四字段） | 是 | 已执行 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest test`（真实 broker 序列化/消费）；证据 `evidence/java/integration-tests.txt` |
| 契约（HTTP / OpenAPI） | 否 | planned | 本 change 不交付 HTTP 层；owner=testing-integration；触发条件=接入 Export API/BFF 时补 OpenAPI 契约测试 |
| 故障注入（重复 / 乱序） | 是 | 已执行 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest test`；证据 `evidence/java/integration-tests.txt` |
| 故障注入（重启 / 回滚） | 是 | 已执行 | `mvn -B -Dtest=RestartRecoveryTest test`；证据 `evidence/java/restart-tests.txt` |
| 故障注入（副本超时） | 否 | N/A | 真实 Java 切片无只读副本 |
| 故障注入（客户端断连） | 否 | planned | 真实 Java 切片无 HTTP 流式响应；owner=testing-integration；触发条件=接入流式下载 |

> **禁止**把 planned 写成「是」；校验器对「是 + planned/N/A」判矛盾。

## 4′. 结构性风险 → 用例 → 断言（故障推导）

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |
|---------|----------|------------------------------|------------|--------------------|---------------|-------------|------------|
| S1 | 时间边界（截止前 / 恰好 / 后） | 未触发: 本切片无截止时间业务 | — | — | L1 | — | N/A: 未触发 |
| S2 | 跨节点乱序 | 版本字段 + 分区消费 | `outOfOrderKeepsNewerStatus` | 最终 status=SHIPPED；rejected 审计=1；processed=2 | L2 | 嵌入式 Kafka + 文件 H2 | AS-JIE-3 |
| S3 | 重复投递与并发 | 至少一次语义 + eventId | `duplicateDeliveryAppliedOnce` | processed 行=1；applied 审计=1；状态只变一次 | L2 | 同上 | AS-JIE-3 |
| S4 | 部分成功后崩溃 / 重放 | 单事务 + 手动 ack | `rollbackThenRedeliverExactlyOnce` | 回滚后无部分写入；重投后 applied 计数=1 | L2 | 同上 | AS-JIE-4 |
| S5 | 极端负载与恢复（积压） | 未触发: 无吞吐/积压声明 | — | — | L3 | — | N/A: 未触发 |
| S6 | 依赖变慢或断连 | 未触发: 无外部依赖（broker/DB 本地） | — | — | L3 | — | N/A: 未触发 |
| S7 | 多实例共享状态（同进程多消费者） | concurrency=2 的两个消费者共享同一 DB | `twoConsumersNoDoubleApply` | 同一事件只 applied 一次 | L3 | 嵌入式 Kafka（2 分区）+ H2 | AS-JIE-3 |

## 4″. 反向验证

| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |
|------------------------|-----------------|-------------------------|------------------------|
| 移除版本单调守卫 | `outOfOrderKeepsNewerStatus` | `bash scripts/java-slice-mutation.sh version-guard` → 测试 FAIL；证据 `evidence/mutation/version-guard.txt` | 抓住 |
| 移除幂等去重（单元） | `duplicateEventIdIsNotAppliedTwice` | `bash scripts/java-slice-mutation.sh idempotency` → 测试 FAIL；证据 `evidence/mutation/idempotency.txt` | 抓住 |
| 移除幂等去重（集成） | `duplicateDeliveryAppliedOnce` | `bash scripts/java-slice-mutation.sh idempotency-integration` → 测试 FAIL；证据 `evidence/mutation/idempotency-integration.txt` | 抓住 |
| 拆成非事务两步写 | `rollbackThenRedeliverExactlyOnce` | `bash scripts/java-slice-mutation.sh transaction` → 测试 FAIL；证据 `evidence/mutation/transaction.txt` | 抓住 |
| 评分表留空一行 | `intent_eval.py validate` | `python3 eval/intent/runner/intent_eval.py validate --suite blind` → 非零；证据 `evidence/intent/mutation-empty-row.txt` | 抓住 |
| 声明行改「是 + planned」 | `verify.py test-evidence` | `python3 scripts/verify.py test-evidence --strict` → FAIL；证据 `evidence/gates/test-evidence-mutation.txt` | 抓住 |

## 4‴. 双向样本（本 change 新增 / 修改验证项）

> 每个新增或被修改的验证项成对给出必过 `G-` 与必失败 `B-` 样本；既有验证项不追溯，触发条件 = 其下次被修改。

| VM ID | 必过样本（G-） | 必失败样本（B-） | 证据命令 |
|-------|----------------|------------------|----------|
| IBE-R1-1 | G-IBE-LEAK：13 条盲测输入 0 命中 | B-IBE-LEAK：注入答案 token 后命中（退出非零） | `python3 eval/intent/runner/intent_eval.py check-leakage`；`evidence/intent/runner.txt`；注入证据 `evidence/intent/leakage-injected.txt` |
| IBE-R2-1 | G-IBE-COMPLETE：13+18 行全填 → 0 | B-IBE-EMPTY：删去一行 → 非零 | `... validate --suite blind --scorecard <temp>`；元测试 `test_intent_rejects_empty_row` |
| IBE-R3-1 | G-IBE-REPORT：报告含模型/提示词/revision/评审人 | B-IBE-NOREVIEWER：报告缺评审人字段 → 不成立 | 人工核对 `eval/intent/report.md` 头部 |
| IBE-R4-1 | G-IBE-BEFORE：修前 FAIL | B-IBE-AFTERONLY：只有修后 PASS → 不满足 | `... retest known-miss`；`evidence/intent/runner.txt` |
| JIE-R1-1 | G-JIE-BUILD：`mvn -B test` 11 绿 | B-JIE-BUILD：变异后 `mvn` 非零 | `evidence/java-mvn-test.txt`；`evidence/mutation/*.txt` |
| JIE-R2-1 | G-JIE-IMPACT：impact ⊆ diff 且既有修改 ⊆ impact | B-JIE-MISSING：impact 含 diff 外文件 → FAIL | `scripts/java-impact-diff-check.sh`；元测试 `test_impact_diff_detects_missing_file` |
| JIE-R3-1 | G-JIE-DUP：重复投递 applied=1、delivery=2 | B-JIE-DUP：去掉幂等 → applied=2 | `evidence/java/integration-tests.txt`；`evidence/mutation/idempotency-integration.txt` |
| JIE-R4-1 | G-JIE-MUT：4 条变异均被抓 | B-JIE-NOTCAUGHT：变异后仍绿（脚本判 NOT CAUGHT） | `bash scripts/java-slice-mutation.sh <variant>` |
| JIE-R5-1 | G-JIE-TRAIT：判定表含 5 信号 | B-JIE-FAKE：同步计算却声称分布式 → 不满足 | `evidence/java/trait-check.md`；元测试 `test_trait_check_recorded` |
| OE-R9-1 | G-OE-PERF：20 样本 P95 ≤ 30s | B-OE-PERF：阈值收紧到 0.000001s → 判 FAIL | `evidence/perf/order-export-100k.json`；`evidence/perf/red.txt`；`... -k perf_100k` |
| TE-R7-1 | G-TE-CLAIM：每条声明有状态与证据 | B-TE-CONTRADICTION：「是 + planned」→ FAIL | `... selftest`；元测试 `test_test_evidence_strict_passes` |
| TE-R8-1 | G-TE-PLANNED：planned 不计通过 | B-TE-COUNTED：planned 计为通过 → selftest 抓 | `python3 scripts/verify.py selftest` |

## 4⁗. 既有验证项缺口登记

既有流水线验证项（非本 change 新增）不追溯；触发条件 = 其下次被修改时补 G/B 成对样本。

## 5. 覆盖率 / 变异 / 属性 / CI / flaky

### 5.1 覆盖率门槛
未配置 JaCoCo（样例工程）；以关键路径用例计数替代：11 个 Java 测试 + 4 条定向变异；触发条件=接入覆盖率工具后改为行覆盖门槛。

### 5.2 变异测试
不使用 PIT（未在本地缓存）；采用定向变异脚本（版本守卫、幂等单元级、幂等集成级、事务）四条，要求全部被抓；频率每次 PR。

### 5.3 属性测试
N/A: 本 change 无属性测试框架。

### 5.4 CI
本地命令模拟：`mvn -B test`、`python3 -m unittest`、`scripts/order-export-bench.py`、`verify.py all`；产物入 `evidence/`。

### 5.5 flaky 策略
Java 集成测试用条件等待（Awaitility）+ 有界超时；禁止 sleep；失败重试 ≤1，连续失败记 gap。

## 6. flaky 策略（摘要指针）

见 §5.5。

## 7. 测试数据策略

- 合成订单与事件，无 PII；H2 每用例独立临时目录；broker 每次测试类启动/关闭。
- 100k 夹具合成生成，不落共享环境。
