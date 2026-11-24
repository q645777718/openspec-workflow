# 验收报告：acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Branch**: `fix/acceptance-gap-closure`（基线 `master` @ `2194f07`）
**日期**: 2026-11-24
**结论摘要**: 三项验收缺口均已用**可复跑证据**收口；未执行项已明确标 `N/A` / `planned`，不计为已验证。仍依赖真实部署环境的项列于 §4。

## 1. 逐项结论

| # | 验收项 | 结论 | 证据（命令 + 输出/文件） |
|---|--------|------|--------------------------|
| 1.1 | 12+ 条历史需求盲测、隐藏后续信息 | **PASS** | 13 条 `eval/intent/blind/`；`python3 eval/intent/runner/intent_eval.py check-leakage` → 0 命中（`evidence/intent/runner.txt`） |
| 1.2 | 保留既有 18 条并建立可复跑评测流程 | **PASS** | `... validate --suite legacy` → 18/18；评分表见 `.opencode/skills/grill-with-docs/tests/grill-intent-cases.md` 与 `eval/intent/scorecard.md` |
| 1.3 | 每例四项判定 + 判分依据 + 通过率 | **PASS** | blind **11/13（84.6%）**；漏检 2（B01/B11）、无依据新增 0、可自答问题 0（`eval/intent/report.md`） |
| 1.4 | 至少一个已知漏问有反例与修后复测 | **PASS** | `... retest known-miss` → before=FAIL after=PASS；反例 `B-OE-STALE`（`runs/known-miss-before-after.md`） |
| 1.5 | 不把格式校验/fixture 通过写成模型通过 | **PASS** | runner 只校验完备性；报告声明 `isolation=degraded` 与人工签核待定；未发现「格式校验通过」类判分依据 |
| 2.1 | 真实 Java 切片 + CodeGraph 入口/调用链/写入点/邻近测试 | **PASS** | `examples/java-order-service/`；CodeGraph 1.6.2，20 files / 274 nodes / 379 edges（`evidence/codegraph/`） |
| 2.2 | 真实变更 + 新测试通过 | **PASS** | `mvn -B test` → **11 tests, Failures: 0**（`evidence/java-mvn-test.txt`） |
| 2.3 | 关键错误变异被测试抓到 | **PASS** | 4 条变异均 `MUTATION CAUGHT`（version-guard / idempotency / idempotency-integration / transaction） |
| 2.4 | CodeGraph 影响面与实际 diff 对得上 | **PASS** | `scripts/java-impact-diff-check.sh` → `IMPACT-DIFF CHECK: PASS`；impact ⊆ diff，既有修改文件缺失集为空 |
| 2.5 | 乱序/重复投递确定性案例 | **PASS** | `duplicateDeliveryAppliedOnce`（delivery=2、applied=1、status=PAID）；`outOfOrderKeepsNewerStatus`（SHIPPED、rejected=1） |
| 2.6 | 重启/部分失败/恢复案例 | **PASS** | `restartKeepsStateAndAppliesOnce`（同 group 跨 context，delivery=2、applied=1）；`rollbackThenRedeliverExactlyOnce`（回滚+重投恰好一次） |
| 2.7 | 断言最终状态与副作用次数，不只断言返回值 | **PASS** | 断言 `orders` 状态、`processed_events` 行数、`audit` 计数、`delivery_log` 计数 |
| 2.8 | 不靠 sleep 猜时序 | **PASS** | `rg "Thread\.sleep"` → 0；全部 Awaitility 条件等待 |
| 2.9 | 分布式特征判定或 N/A 依据 | **PASS** | `evidence/java/trait-check.md`：异步消息 + 共享 DB + 多消费者（同进程）+ 重试 + 重启；未触发 N/A 路径并登记其依据 |
| 3.1 | 策略表/coverage/结果/质量度量/审查报告逐项对账 | **PASS** | `docs/examples/order-export/claims-ledger.md`：verified 7 / N/A 2 / planned 5 / 无证据声明 0 |
| 3.2 | 每项不匹配 → 真实验证或 N/A/planned | **PASS** | 活文档 test-strategy §4 三态化；归档勘误逐条列出（`evidence/archive-errata/`） |
| 3.3 | 100k/30s 用可复现基准报告样本数/分布/P95 | **PASS** | `python3 scripts/order-export-bench.py --samples 20 --out …/order-export-100k.json` → samples=20，P50=0.195704s，**P95=0.208598s**，max=0.209417s，5.38MB |
| 3.4 | 门禁不把未执行项算为已验证 | **PASS** | `verify.py test-evidence --strict` 对「是 + planned/N/A」判矛盾；selftest 负样本抓住；`planned`/`N/A` 不计通过 |
| 4.1 | `python3 scripts/verify.py all` | **PASS** | `PASS=37 FAIL=0 SKIP=2`；「OpenSpec 产物齐全」pass；「业务门禁通过」pass；exit 0（`evidence/verify-all.txt`） |
| 4.2 | `python3 scripts/verify.py selftest` | **PASS** | exit 0，全部负样本被抓住（`evidence/verify-selftest.txt`） |
| 4.3 | 订单导出狗粮测试与变异 | **PASS** | `Ran 20 tests ... OK`；`MUTATION CAUGHT`（`evidence/dogfood/`） |
| 4.4 | Java 构建/测试/故障注入/集成 | **PASS** | `Tests run: 11, Failures: 0`；4 条变异抓住；集成/重启/回滚均绿（`evidence/java/`、`evidence/mutation/`） |
| 4.5 | 逐项 PASS/FAIL/NOT EVALUATED 验收报告 | **PASS** | 本文件 |

## 2. 最终运行记录（原始输出已落盘）

| 运行 | 命令 | 结果 | 落点 |
|------|------|------|------|
| 全量校验 | `python3 scripts/verify.py all` | PASS=37 / FAIL=0 / SKIP=2；两组 pass；exit 0 | `evidence/verify-all.txt` |
| 量具自证 | `python3 scripts/verify.py selftest` | exit 0；全部负样本被抓住 | `evidence/verify-selftest.txt` |
| 狗粮测试 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -v` | Ran 20 tests, OK | `evidence/dogfood/tests-out.txt` |
| 狗粮变异 | `python3 scripts/dogfood-order-export-mutation.py` | MUTATION CAUGHT，exit 1 | `evidence/dogfood/mutation-out.txt` |
| 100k 基准 | `python3 scripts/order-export-bench.py --samples 20 --out …/order-export-100k.json` | P95=0.208598s ≤ 30s；20 样本 | `evidence/perf/order-export-100k.json`、`summary.md` |
| Java 构建/测试 | `cd examples/java-order-service && mvn -B test` | Tests run: 11, Failures: 0 | `evidence/java-mvn-test.txt` |
| Java 故障/集成 | `mvn -B -Dtest=OrderEventConsumerIntegrationTest test`；`-Dtest=RestartRecoveryTest` | 4 + 2 tests，0 failures | `evidence/java/integration-tests.txt`、`restart-tests.txt` |
| Java 变异 | `bash scripts/java-slice-mutation.sh <variant>` | 4/4 MUTATION CAUGHT | `evidence/mutation/` |
| CodeGraph | `bash scripts/java-codegraph-evidence.sh`；`scripts/java-impact-diff-check.sh` | 1.6.2；对账 PASS | `evidence/codegraph/` |
| 意图评测 | runner validate/leakage/retest | blind 11/13；legacy 18/18；泄漏 0；known-miss before=FAIL/after=PASS | `evidence/intent/` |
| 元测试 | `python3 -m unittest tests.test_acceptance_gap_closure -v` | Ran 15 tests, OK | `evidence/meta-tests.txt` |

## 3. 证据诚实性核对（本 change 的核心）

- **测试声明**：活文档每个「已执行」都有命令与证据文件；`planned`/`N/A` 带 owner/触发或理由；校验器对「是 + planned/N/A」判矛盾，selftest 负样本抓住。
- **性能**：绿 JSON 与红样本**分离**（红跑不写绿文件）；全仓 P95/max 仅一套数值，与 JSON 逐位一致。
- **归档**：原归档文件未改，失实声明以勘误逐条标记（`evidence/archive-errata/2026-11-24-order-export-dogfood.md`）。
- **Java**：`delivery_log` 哨兵使「恰好一次」断言先等第二次投递，避免空断言；4 条变异证明测试依赖守卫。
- **意图**：runner 不判语义；评分表为 agent 预填，报告显式声明自评局限与人工签核待定。
- **未执行项**：OpenAPI/BFF/副本/断连/服务端 P95 等均为 `planned`/`N/A`，未被任何门禁计为已验证。

## 4. 仍依赖真实部署环境的项（NOT EVALUATED / planned）

| 项 | 状态 | 说明 |
|----|------|------|
| 服务端/BFF P95 与容量 | planned | 当前基准只代表参考实现（CL-14）；需真实部署与压测 |
| OpenAPI / HTTP 契约（403/413/429/200+csv） | planned | 本 change 无 HTTP 层（CL-08/CL-09） |
| BFF 真实下载链路 | planned | 无 BFF（CL-10） |
| 客户端断开 | planned | 无流式响应（CL-12） |
| 只读副本超时 | N/A | 无副本（CL-11） |
| 多进程/分区再均衡/网络分区 | 未覆盖 | 仅同进程 `concurrency=2`；trait-check 已声明 |
| JVM 崩溃恢复 | 未覆盖 | 只覆盖 Spring context 重启 |
| 毒消息 DLQ/告警 | planned | 3 次重试后跳过；design 已声明 |
| 安全专项/渗透测试 | 无归属角色 | 架构级检查不替代；属已知空白 |

## 5. 过程偏离（如实登记，不掩盖）

1. **实现先于 G2 pass**：实现与 Phase 3 证据在 G2 attempt-1 return 之前已开始；workpad 时间戳未篡改，已在 Confusions 登记。
2. **G2/G4 次序**：Phase 4 审查与 G3 证据冻结存在交叉；最终以 G2（attempt 7）与 G3/G4 门禁行为准，并在 workpad 保留历史行。
3. **QC 轮次**：Phase 2 共 7 轮（1–6 return，7 pass）；六项阻塞中含 3 项证据诚实性缺陷（性能红跑覆盖绿证据、声明语义漂移、错误指针），均已在最终树中修复。
4. **技能测试资产**：仅更新 `grill-with-docs/tests/grill-intent-cases.md` 的评分表，`SKILL.md` 与 `intent-registry.md` 字节未变，并已 `record-skills` 重建基线。

## 6. 结论

- 三项验收缺口的**可执行证据均已落盘且可复跑**；未执行项均有明确状态，未被伪装为已验证。
- 结论**只对上述覆盖范围成立**；`PASS` 不等于「代码没有问题」。正确性缺陷、安全专项/渗透、性能退化判定不在本报告覆盖范围（通道与已知空白见 `review-report.md` 各轴）。
- 人工签核（意图评测）仍待用户完成；该项通过率仅在 agent 预填范围内成立。
