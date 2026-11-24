# 验收样本集: acceptance-gap-closure

**产出者**: Phase 1（`testing-acceptance-author`）  **消费方**: Phase 3 实现专家（测试来源）
**同轮纪律**: 与 `design.md` 同轮非空。
**对抗视角**: 产出偏空值/并发/回滚/越权，不是实现者自证。

| 判据 | 层（L1/L2/L3） | VERIFY（可执行命令，或 `N/A` + 理由） | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） |
|------|----------------|--------------------------------------|--------------------------|------------------------------|
| AS-IBE-1 | L1 | `python3 eval/intent/runner/intent_eval.py validate --suite blind` | 13 行全填 → 退出 0 | 任一空 → 退出非零 |
| AS-IBE-2 | L1 | `python3 eval/intent/runner/intent_eval.py stats` | 输出通过率/漏检/误报 | 缺 run 记录 → 拒绝统计 |
| AS-IBE-3 | L1 | `python3 eval/intent/runner/intent_eval.py check-leakage` | 无泄漏 → 0 命中 | 注入答案串 → 命中并失败 |
| AS-IBE-4 | L1 | `python3 eval/intent/runner/intent_eval.py validate --suite legacy` | 18 行全填 → 0 | 空缺 → 非零 |
| AS-CAP-1 | L2 | `python3 -m unittest ... -k row_cap` | 100000 行成功 | 100001 行 → 413 |
| AS-JIE-1 | L3 | `mvn -B test`（`examples/java-order-service`） | 全部测试绿 | 编译失败/用例失败 → 非零 |
| AS-JIE-2 | L2 | `bash scripts/java-impact-diff-check.sh` | impact ⊆ diff；既有修改文件 ⊆ impact | 缺/多 → 报告 FAIL |
| AS-JIE-3 | L2 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest test` | 重复/乱序 → 最终状态正确、副作用=1 | 去掉守卫 → 用例红 |
| AS-JIE-4 | L3 | `mvn -B -Dtest=RestartRecoveryTest test` | 重启/回滚后恰好一次 | 非事务写 → 重复副作用 |
| AS-JIE-5 | L1 | `python3 - <<'PY' ... PY`（见 `evidence/java/trait-check.md`） | 判定异步+共享状态+多消费者 | N/A 时须给理由 |
| AS-TER-1 | L1 | `python3 scripts/verify.py test-evidence --strict` | 声明均有证据或明确 N/A/planned | 「是+planned」→ FAIL |
| AS-TER-2 | L2 | `python3 scripts/verify.py selftest` | 新变异用例被抓 | 未捕获 → FAIL |
| AS-OE-1 | L2 | `python3 -m unittest ... -k perf_100k` + `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/acceptance-gap-closure/evidence/perf/order-export-100k.json` | P95 ≤ 30s；样本数/分布入 JSON | 阈值收紧到 0.000001s → FAIL（`evidence/perf/red.txt`） |
| AS-AGC-1 | L3 | `python3 scripts/verify.py all` | 分组三态无空格 | 任一 FAIL → 退出 1 |

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-1 | AS-IBE-1, AS-IBE-2, AS-IBE-4 | 盲测与 18 条评分 |
| REQ-2 | AS-IBE-4 | 已知漏问复测 |
| REQ-3 | AS-JIE-1, AS-JIE-2 | Java 构建与影响面对账 |
| REQ-4 | AS-JIE-3, AS-JIE-4 | 分布式故障 |
| REQ-5 | AS-JIE-5 | 分布式特征判定 |
| REQ-6 | AS-TER-1 | 声明对账 |
| REQ-7 | AS-OE-1, AS-CAP-1 | 100k 基准 + 容量边界 |
| REQ-8 | AS-TER-1, AS-TER-2 | 未执行不计已验证 |
| REQ-9 | AS-AGC-1 | 最终运行与报告 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| 评分表空缺 | AS-IBE-1 | 非零退出 |
| 答案泄漏 | AS-IBE-3 | 命中即失败 |
| 重复投递 | AS-JIE-3 | 副作用=1 |
| 乱序覆盖 | AS-JIE-3 | 版本不回退 |
| 处理中崩溃 | AS-JIE-4 | 恰好一次 |
| 声明超证据 | AS-TER-1 | 矛盾判失败 |
| 性能超预算 | AS-OE-1 | P95>30s 失败 |
| 容量超限 | AS-CAP-1 | 100001 行 413 |

## seam × 边界类勾选

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S1 Kafka | AS-JIE-3（缺字段拒绝） | AS-JIE-3（同版本） | N/A: 无大小上限声明 | AS-JIE-3（非法 JSON） | AS-JIE-3 | AS-JIE-4 | AS-JIE-3 | AS-JIE-4 | AS-JIE-4 | N/A: 无吞吐声明 |
| S2 H2 | AS-JIE-3（无订单） | AS-JIE-3（version 相等） | AS-CAP-1（100001） | AS-JIE-3（未知状态） | AS-JIE-3 | AS-JIE-4 | AS-JIE-3 | AS-JIE-4 | AS-JIE-4 | AS-OE-1 |
| S3 评测 | AS-IBE-1 | AS-IBE-1 | N/A: 无规模声明 | AS-IBE-3 | N/A: 无事件 | N/A: 无运行时 | AS-IBE-2 | AS-IBE-4 | N/A: 单进程 | AS-OE-1 |

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 幂等 | L2 | `mvn -B -Dtest=...duplicateDeliveryAppliedOnce test` | 单次 → 生效一次 | 重复 → 仍一次 |
| QAS-2 乱序 | L2 | `mvn -B -Dtest=...outOfOrderKeepsNewerStatus test` | 顺序 → 最新 | 乱序 → 保持最新 |
| QAS-3 恢复 | L3 | `mvn -B -Dtest=RestartRecoveryTest test` | 无失败 → 一次 | 失败+重启 → 一次 |
| QAS-4 性能 | L2 | `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/acceptance-gap-closure/evidence/perf/order-export-100k.json` | 100k → P95≤30s | 阈值收紧 → FAIL（`evidence/perf/red.txt`） |
| QAS-5 评测 | L1 | `python3 eval/intent/runner/intent_eval.py validate` | 全填 → 0 | 空缺 → 非零 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 测试生产者 → 嵌入式 broker → listener → service → H2 → 查询断言 |
| VERIFY | `mvn -B -Dtest=WalkingSkeletonTest test` |
| 完成层 | L3（端到端） |
| 禁止 | 只单测 service、只启动 context、只 mock broker |

## 闭环门闩（跨 seam / 跨进程 change 必填）

| 字段 | 值 |
|------|-----|
| 门闩 | 事件从生产到状态落库并可通过仓储读回 |
| VERIFY | `mvn -B -Dtest=WalkingSkeletonTest test`（L3） |
| 禁止 | 只断言 handler 返回值；只断言消息被消费 |

### 闭环 hop 证据（强制）

> 落点：`evidence/closed-loop.md`。

| hop-id | 声明边（from → to） | 来源（IX/AS） | CodeGraph 命令摘要 | 结论 | 处置 |
|--------|---------------------|---------------|-------------------|------|------|
| H1 | Producer → Kafka topic | AS-JIE-3 | `codegraph explore "order status event consumer"` | WIRED | — |
| H2 | Kafka topic → OrderEventConsumer | AS-JIE-3 | `codegraph callers applyEvent` | WIRED | — |
| H3 | OrderEventConsumer → OrderStatusService | AS-JIE-3 | `codegraph callees applyEvent` | WIRED | — |
| H4 | OrderStatusService → H2 | AS-JIE-4 | `codegraph impact applyEvent` + 集成测试 | WIRED | — |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | 移除版本守卫 | 乱序用例红 | AS-JIE-3 |
| 种红 | 移除幂等去重 | 重复用例红 | AS-JIE-3 |
| 种红 | 把单事务拆成两步写 | 回滚用例红 | AS-JIE-4 |
| 种红 | 评分表留空一行 | runner 非零 | AS-IBE-1 |
| 种红 | 声明行改「是 + planned」 | 校验器 FAIL | AS-TER-1 |
| 回滚 | 恢复实现 | 复绿 | 同上 |
| 证据 | 命令 + 输出入 evidence | 非口头 | 同上 |

## 样本缺口

- 本 change：矩阵项均有 AS 行；缺口 = 0。
