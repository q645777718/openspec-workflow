# Archive Report: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**归档时间**: 2026-11-24T16:45+0800
**基线**: `master` @ `2194f07`
**分支**: `fix/acceptance-gap-closure`
**结论**: 归档（三项验收缺口的证据已收口；未执行项明确标 N/A / planned）

## 1. 交付摘要

| 任务 | 交付 |
|------|------|
| 任务 1 意图盲测 | `eval/intent/`：13 条隐藏答案输入 + 答案键 + runner + 评分表（blind 11/13；legacy 18/18）+ 已知漏问修前 FAIL / 修后 PASS；技能测试文件评分表已填并 `record-skills` |
| 任务 2 Java 闭环 | `examples/java-order-service/`：Spring Boot 3.3.5 + 嵌入式 Kafka + 文件 H2；11 tests 绿；4 条变异被抓；CodeGraph 1.6.2 取证 + impact↔diff 对账 PASS；乱序/重复/重启/回滚/多消费者用例；`delivery_log` 哨兵防空断言 |
| 任务 3 声明对账 | 100k 基准（20 样本 P95=0.208598s）；活文档 test-strategy 三态化；`claims-ledger`（7 verified / 2 N/A / 5 planned / 0 无证据）；归档勘误；`test-evidence` 声明矛盾判定 + selftest 负样本 |
| 最终运行 | `verify.py all` PASS=37 / FAIL=0 / SKIP=2；`selftest` exit 0；狗粮 20 tests + 变异；Java 11 tests + 4 变异；元测试 15 tests |

## 2. 门禁记录（台账内）

| gate | 结论 | attempt | baseline-hash | verified |
|------|------|---------|---------------|----------|
| G0 | pass | 2 | `3e69ccf1eefb` | true |
| G2 | pass | 7 | `d7f94be3c22f` | true |
| G3 | pass | 1 | `c57903ae49af` | true |
| G4 | pass | 1 | `35d9056b807a` | true |

QC 6 轮 return → 第 7 轮 pass；Phase 4 2 轮 return → 第 3 轮 pass。历史行保留在 workpad。

## 3. 已知限制与遗留

- 意图评分为 **agent 预填**，人工签核待用户完成（`isolation=degraded`）。
- 服务端/BFF P95、OpenAPI 契约、BFF 下载、客户端断连：`planned`（依赖真实部署环境）。
- 只读副本超时：`N/A`（切片无副本）。
- 多进程/分区再均衡/网络分区、JVM 崩溃、毒消息 DLQ：未覆盖（trait-check 与 claims 已声明）。
- 安全专项/渗透测试、正确性缺陷、性能退化判定：本流水线无归属角色（已知空白）。
- 过程偏离：实现先于 G2 pass、Phase 4 与 G3 证据冻结交叉；workpad 时间戳未篡改，`Confusions` 已登记。
- 归档目录为只读；后续修订须由新 change 承接。

## 4. 证据落点

`evidence/verify-all.txt`、`verify-selftest.txt`、`meta-tests.txt`、`dogfood/`、`java/`、`mutation/`、`codegraph/`、`perf/`、`intent/`、`archive-errata/`、`test-results.md`、`requirement-trace.md`、`coverage-matrix.md`、`quality-metrics.md`。
