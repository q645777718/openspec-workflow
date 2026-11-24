# Review Report: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Fixed point**: `master`（merge-base `2194f07`）
**审核范围**: `git diff master...HEAD`（HEAD `14dc792`；含 `examples/java-order-service/**`、`examples/order_export/**`、`eval/intent/**`、`scripts/{verify.py,order-export-bench.py,java-*.sh}`、`tests/test_acceptance_gap_closure.py`、`docs/examples/order-export/**`、`openspec/changes/acceptance-gap-closure/**`、`openspec/specs/order-export/spec.md`、`docs/adr/0007..0009`）
**结论**: `pass`
**返工模式**：`—`
**attempt**: `3`
**被审产物集**: 上述 163 文件（实现产物集 + 规约集）

## Standards

- 无硬违规。`applyEvent` 约 25 行，类小而专，构造参数 4 个（<8 软预算）；测试夹具按类集中，arrange 无同类裸构造 ≥3。
- 无 `Thread.sleep` / `time.sleep`；Python 目标文件 `ast.parse` 全通过；无死代码。
- 命名与错误处理清晰：`ApplyResult` 枚举；`tryInsert` 用 `DuplicateKeyException` 判定重复；审计只追加。
- 残余（advisory）：`design.md` §14 第 2 步已按实现修正为「行锁后查存在、marker 最后写」；`examples/order_export/tests` 的性能用例只断言 `csv_bytes>0` 与 `p95≤30`，样本数约束由 `test_bench_requires_20_samples` 与 JSON 证据承担。

### 本轴未覆盖

- **正确性缺陷** —— 本轴不判定；本流水线**无归属角色**（规约集登记的已知空白，触发条件 = 为其设立角色的 change 被提出）。通道：Phase 3 实现者 / `testing-reality-checker`。
- **安全专项测试 / 渗透测试** —— 本轴只做规范/坏味道；架构级安全由 Architecture & Risk 轴承担，**不替代**专项测试（本流水线无执行角色）。
- **性能退化判定** —— 本轴不判定；`testing-performance-benchmarker` 只出证据、不评判。

## Spec

- R9（100k 基准）与 delta/共享规约一致：20 样本、P50/P95/max/env、P95≤30s；证据 JSON 与文档同值（P95=0.208598、max=0.209417）。
- 共享规约 R1–R9 齐，R↔V 差集为空；`delivery_log` 定位为投递哨兵（非需求项），未污染规约。
- 版本守卫在服务层，`UPDATE` 不带版本谓词，与 design 一致；幂等由 `processed_events` 主键 + `tryInsert` 判定。
- 无 scope creep：无 HTTP/OpenAPI/BFF；此前的查询控制器已移除。
- 残余（advisory）：delta spec 的 DoD 勾选状态属 Phase 3/G3 产物状态，不在本轴判定。

### 本轴未覆盖

- **正确性缺陷** —— 无归属角色（同上）。
- **安全漏洞** —— 本轴只查规约符合度；安全由架构轴做架构级检查，不替代专项测试。
- **性能退化** —— 不判定；基准只出证据。

## Architecture & Risk

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | 存在且四节齐全 | `architecture-fitness.md` |
| 高优 QAS fitness | 5 条均「命令 + 频率 + 断言 + 指针」 | §2 |
| Seam 影响面 | S1 callers=5、S2 impact 3 files/6 symbols；S3 合法 N/A | §3；`evidence/codegraph/` |
| ADR 一致性 | 0007–0009 可解析，含 Consequences/Revisit | §4；`docs/adr/INDEX.md` |

### Finding

| # | 类别 | 位置 | 发现 | 依据 | 建议 |
|---|------|------|------|------|------|
| A1 | 文档一致性 | `design.md` §14 | 第 2 步曾写「插入 processed_events；主键冲突即重复」，与实现「先 exists、marker 最后写」不符 | 实现 `OrderStatusService` | 已改为「行锁后查存在、marker 最后写」 |
| A2 | 失败模式 | `AppConfig.java` / design §14 | 毒消息 3 次立即重试后跳过，无 DLQ/告警；已声明 planned | `design.md` §14 | 生产化时补 DLQ；示例范围声明为 planned |
| A3 | 证据新鲜度 | `evidence/codegraph/` | CodeGraph 证据曾落后于 HEAD；已重生成（`revision=14dc792`） | `env.txt` | 冻结前重生成 |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| HTTP/OpenAPI/BFF/断连 | N/A | Non-Goals；claims CL-08..CL-12 planned/N/A |
| 只读副本超时 | N/A | 切片无副本（CL-11） |
| 生产 SLO/容量 | N/A | 仅参考实现基准；CL-14 planned |
| 多进程/再均衡/JVM 崩溃 | N/A | 同进程 `concurrency=2`；trait-check 已声明 |
| 安全渗透测试 | N/A | 无归属角色；架构轴不替代 |

### 隔离状态

- 独立 sub-agent：是（`isolation=new-context`）
- 只读工具：是
- 未隔离时不得宣称独立验证：本报告为独立新上下文；模型与实现同族（`model-diversity=degraded`，非硬门禁）

### 本轴未覆盖

- **正确性缺陷** —— 无归属角色（已知空白）。
- **安全专项/渗透** —— 仅架构级检查，不替代专项测试。
- **性能退化判定** —— 只出证据、不评判。
- **发布/供应链安全** —— 属 `release-verification`（本 change 未声明发版）。

## 代码质量度量

引用 `evidence/quality-metrics.md`（整表 N/A，理由：示例工程不交付生产应用）。

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A | 示例未接静态分析工具 |
| 复杂度 | N/A | 无工具；以测试+变异覆盖 |
| 重复率 | N/A | 代码量小 |
| 公共 API 文档 | N/A | 无对外发布 API |
| 依赖/安全 | N/A | 固定版本但未做 SCA；归档遗留风险保留 |

## Operations Readiness

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | N/A | 示例切片，无部署 |
| Rollback | N/A | 无生产状态；测试库 `@TempDir` 独立 |
| Observability | 部分 | 审计表 + delivery_log 哨兵；无指标/追踪（已声明 shallow） |
| Capacity | N/A | 100k 基准只代表参考实现；服务端 P95 planned |
| Failure modes | 部分 | 重复/乱序/回滚/重启有确定性用例；毒消息 DLQ、broker 不可用、长 lag 未覆盖（planned） |
| Runbook | N/A | 无生产进程；脚本自描述 |

## limitations

- 未重跑 Maven/基准/变异；以仓库内真实输出与 `git show` 为准。
- 同模型审查（`model-diversity=degraded`）；六轮 QC 亦未换模型。
- tail 产物（verify-all/selftest/acceptance-report）与本报告同轮由主 Agent 收口；本结论针对 `14dc792` 的代码/规格。
- 正确性、安全专项、性能退化判定不在本报告覆盖范围。

## 结论声明

本结论只对上述覆盖范围成立；`pass` 不等于「代码没有问题」。正确性缺陷（无归属角色）、安全专项测试/渗透测试（架构级检查不替代）、性能退化判定（基准只出证据）均不在本结论判定范围内。
