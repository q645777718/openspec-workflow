# Proposal: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**范围权威**: 用户本轮验收要求（X1–X4）+ Phase 0 决策 D1–D4
**前置**: 基线 `master` @ `2194f07`；Java 21 / Maven 3.9.9 / CodeGraph 1.6.2 / 本地 Maven 缓存可用；Docker daemon 未运行。

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | 三处验收是「声明」而非「证据」：意图测评无执行结果、Java 闭环只有文档形状、狗粮测试策略宣称了未执行的指标。 |
| 交付 | 可复跑的意图盲测评分、真实 Java 切片的故障/变异/CodeGraph 证据、测试声明与证据的逐项对账。 |
| 不做 | 不把未执行的 OpenAPI/BFF/副本超时/断连写成已验证；不重写归档历史。 |
| 人读 brief | `human-brief.md`（与 design 同轮） |

## 1. Problem Statement

可观察事实：

1. `.opencode/skills/grill-with-docs/tests/grill-intent-cases.md` 有 18 条案例，评分表 18 行全空，`Pass rate = passes / 18` 从未有值；仓库无任何 intent runner。
2. 仓库内 Java 文件数 = 0，`pom/gradle` = 0；`implement-trace` 只做关键词/标题形状核对，不验证被引用的 CodeGraph 输出是否存在，也不执行测试。
3. 归档 `2026-11-24-order-export-dogfood` 的 `test-strategy.md` §4 宣称「100k P95≤30s」「OpenAPI 契约」「BFF L3 抽检」「副本超时/客户端断开」，但 19 个测试只覆盖 Python 内存函数的筛选/CSV/权限/容量/FakeClock/Semaphore/审计；性能命令指向不存在的脚本，`18.4s` 自标「模拟」。

不做会怎样：门禁继续把「写了」当「验了」，下游据 `pass` 推断出未审的结论。

## 2. Proposed Solution

按能力切片：

- **意图盲测能力**：13 条历史需求作为隐藏答案的盲测输入 + 既有 18 条回归；机械 runner 只做泄漏检查、评分表完备校验与统计，不自动判过；评分表逐例填四项判定与依据；已知漏问（旧事件覆盖新状态）做修前/修后复测。
- **Java 证据能力**：本仓新建真实 Spring Boot + Maven 切片（嵌入式 Kafka + 文件型 H2），以 TDD 完成一项变更（幂等 + 版本单调），用确定性故障用例验证重复投递、乱序、重启恢复、事务回滚；变异验证测试有效性；CodeGraph 取证并与实际 diff 对账。
- **声明对账能力**：补真实 100k 基准；活文档 test-strategy 每项只能是已执行 / N/A / planned；新增声明台账与归档勘误；扩展校验器使「是 + planned/N/A」判矛盾。

主路径：先证据，后声明；声明不能超过证据。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 本仓新建 Java 切片 | 仓库无 Java，验收要真实代码 | 离线可跑、证据可复现、无外部依赖 | 非生产仓库，代表性有限 | 高 | 采纳（D1） | 用户提供真实 Java 仓库时改选 |
| B Testcontainers + Docker | 更贴近生产 | 真实 Kafka/Postgres | Docker daemon 未运行；复跑依赖容器 | 中 | 否决：当前环境不可跑 | 部署环境提供可用容器运行时 |
| C Python 样例扩充 | 成本最低 | 快 | 正是本 change 要消除的问题 | 高 | 否决：以 Python 冒充 Java 证据 | — |
| D 归档原地改写 | 文档干净 | 无勘误层 | 改写历史证据；基准哈希失配 | 低 | 否决（D3） | 需要对外发布修订版归档时 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 新增 `eval/intent` 评测资产；新增 Java 示例服务；扩展测试证据检查 |
| 上游 / 下游 | 下游门禁读 test-strategy / coverage；本次使其只能引用可复跑证据 |
| 数据 / 契约 | 新增 H2 表（orders / processed_events / audit）；无对外 HTTP 契约变更 |
| 运维 / 部署 | 无生产部署；仅仓库内可复跑脚本 |
| 风险 | 嵌入式 Kafka 启动依赖 JDK 参数；盲测为模型自评 |

## 5. Source Items

- `X1`：任务 1 —— 把意图识别案例变成可评估的盲测
  - `X1a` 18 条案例评分表为空、无模型执行结果
  - `X1b` 至少 10 条历史需求作为盲测输入，隐藏后续澄清/决策/实现/缺陷
  - `X1c` 四项判定 + 漏检/误报 + 总通过率 + 判分依据
  - `X1d` 至少一个已知漏问案例有反例与修复后复测结果
- `X2`：任务 2 —— 用真实 Java 项目验证 CodeGraph 到实现的闭环，并补分布式场景
  - `X2a` 真实 Java 业务切片 + CodeGraph 入口/调用链/写入点/邻近测试证据
  - `X2b` 真实变更 + 新测试通过 + 关键错误变异被抓 + 影响面与 diff 对账
  - `X2c` 确定性的乱序/重复投递案例
  - `X2d` 重启/部分失败/恢复案例
  - `X2e` 无分布式特征时记录 N/A 依据（本切片有特征，需记录判定过程）
- `X3`：任务 3 —— 对齐订单导出狗粮的测试声明与实际证据
  - `X3a` 策略表/coverage matrix/测试结果/质量度量/审查报告逐项对账
  - `X3b` 每项不匹配 → 真实验证或 N/A/planned 并说明范围
  - `X3c` 100k/30s 指标用可复现基准报告样本数、分布、P95
  - `X3d` 未执行项不得被门禁算为已验证
- `X4`：最终运行与验收报告
  - `X4a` `verify.py all`
  - `X4b` `verify.py selftest`
  - `X4c` 狗粮测试与变异
  - `X4d` Java 构建、测试、故障注入/集成测试
  - `X4e` 逐项 PASS / FAIL / NOT EVALUATED 的验收报告

### 5.1 范围表（含 REQ ID）

| 源条目 | REQ ID | 内容 | 三态 | 落点/依据 |
|--------|--------|------|------|-----------|
| X1a | REQ-1 | 18 条评分表填满 | 本次纳入 | 本 change 交付：`eval/intent/scorecard.md` + 技能测试文件 |
| X1b | REQ-1 | 13 条盲测输入与隔离答案 | 本次纳入 | 本 change 交付：`eval/intent/blind/` + `key/` |
| X1c | REQ-1 | 四项判定、漏检/误报、通过率、依据 | 本次纳入 | 本 change 交付：评分表与报告 |
| X1d | REQ-2 | 已知漏问反例 + 修后复测 | 本次纳入 | 本 change 交付：`runs/known-miss-before-after.md` |
| X2a | REQ-3 | 真实 Java 切片 + CodeGraph 证据 | 本次纳入 | 本 change 交付：`examples/java-order-service/` + evidence |
| X2b | REQ-3 | 真实变更 + 变异 + 影响面对账 | 本次纳入 | 本 change 交付：测试/变异/diff 对账 |
| X2c | REQ-4 | 乱序/重复投递确定性案例 | 本次纳入 | 本 change 交付：嵌入式 Kafka 集成测试 |
| X2d | REQ-4 | 重启/部分失败/恢复案例 | 本次纳入 | 本 change 交付：重启与回滚测试 |
| X2e | REQ-5 | 分布式特征 N/A 判定过程 | 本次纳入 | 本 change 交付：选型/架构说明中的判定记录 |
| X3a | REQ-6 | 五类产物逐项对账 | 本次纳入 | 本 change 交付：`claims-ledger.md` + 勘误 |
| X3b | REQ-6 | 每项真实验证或 N/A/planned | 本次纳入 | 本 change 交付：活文档 test-strategy 修正 |
| X3c | REQ-7 | 100k 基准与 P95 | 本次纳入 | 本 change 交付：基准脚本 + 实测结果 |
| X3d | REQ-8 | 未执行不计已验证 | 本次纳入 | 本 change 交付：校验器增强 + 证据 |
| X4a | REQ-9 | `verify.py all` 记录 | 本次纳入 | 本 change 交付：`evidence/verify-all.txt` |
| X4b | REQ-9 | `verify.py selftest` 记录 | 本次纳入 | 本 change 交付：`evidence/verify-selftest.txt` |
| X4c | REQ-9 | 狗粮测试 + 变异 | 本次纳入 | 本 change 交付：`evidence/dogfood/` |
| X4d | REQ-9 | Java 构建/测试/故障 | 本次纳入 | 本 change 交付：`evidence/java/` |
| X4e | REQ-9 | 验收报告三态 | 本次纳入 | 本 change 交付：`acceptance-report.md` |

## 6. Explicit Non-Goals

- 不实现 HTTP/OpenAPI 契约、BFF 下载链路、只读副本与客户端断连；这些保持 planned/N/A 并列入部署依赖。
- 不引入 Testcontainers/Toxiproxy（Docker daemon 未运行）。
- 不重写归档 change 的历史文档；只加勘误。
- 不做并行派发、不改 master、不 push。

## 7. 需求对抗清单（Phase 0 出口）

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 13 条历史需求的「原始输入」是否真的可取得且不含答案？ | 从归档 `prd-input.md` 抽取并做泄漏检查（REQ-1） |
| 2 | 边界条件 | 盲测输入若本身依赖历史上下文（如「继续那个 change」）如何处理？ | 只选可独立理解的需求；依赖上下文的案例标 state 场景（REQ-1） |
| 3 | 验收可测 | 意图识别是语义判断，如何机械验收？ | 机械核只验评分表完备与 run 记录；语义判定交评审人（REQ-1） |
| 4 | 歧义表述 | 见 clarify §2′ 摘要：5 类 / 5 行 → Q1–Q4 | 已在 clarify 关闭（D1–D4） |
| 5 | NFR | 100k/30s 到底测什么？ | 只测参考实现，服务端 P95 标 planned（REQ-7） |

### 源材料条目清单

- `X1`：任务 1 意图盲测
- `X1a`：见 §5 源条目 X1a
- `X1b`：见 §5 源条目 X1b
- `X1c`：见 §5 源条目 X1c
- `X1d`：见 §5 源条目 X1d
- `X2`：任务 2 Java 闭环
- `X2a`：见 §5 源条目 X2a
- `X2b`：见 §5 源条目 X2b
- `X2c`：见 §5 源条目 X2c
- `X2d`：见 §5 源条目 X2d
- `X2e`：见 §5 源条目 X2e
- `X3`：任务 3 测试声明对账
- `X3a`：见 §5 源条目 X3a
- `X3b`：见 §5 源条目 X3b
- `X3c`：见 §5 源条目 X3c
- `X3d`：见 §5 源条目 X3d
- `X4`：最终运行与验收报告
- `X4a`：见 §5 源条目 X4a
- `X4b`：见 §5 源条目 X4b
- `X4c`：见 §5 源条目 X4c
- `X4d`：见 §5 源条目 X4d
- `X4e`：见 §5 源条目 X4e

### 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|---|---|---|---|
| X1 | 任务 1 意图盲测 | 本次纳入 | 见子项 |
| X1a | 见 §5 X1a | 本次纳入 | `acceptance-gap-closure` / T06 |
| X1b | 见 §5 X1b | 本次纳入 | `acceptance-gap-closure` / T06 |
| X1c | 见 §5 X1c | 本次纳入 | `acceptance-gap-closure` / T06 |
| X1d | 见 §5 X1d | 本次纳入 | `acceptance-gap-closure` / T07 |
| X2 | 任务 2 Java 闭环 | 本次纳入 | 见子项 |
| X2a | 见 §5 X2a | 本次纳入 | `acceptance-gap-closure` / T01,T02 |
| X2b | 见 §5 X2b | 本次纳入 | `acceptance-gap-closure` / T03,T04,T05 |
| X2c | 见 §5 X2c | 本次纳入 | `acceptance-gap-closure` / T03 |
| X2d | 见 §5 X2d | 本次纳入 | `acceptance-gap-closure` / T03 |
| X2e | 见 §5 X2e | 本次纳入 | `acceptance-gap-closure` / W0,T01 |
| X3 | 任务 3 测试声明对账 | 本次纳入 | 见子项 |
| X3a | 见 §5 X3a | 本次纳入 | `acceptance-gap-closure` / T08 |
| X3b | 见 §5 X3b | 本次纳入 | `acceptance-gap-closure` / T08 |
| X3c | 见 §5 X3c | 本次纳入 | `acceptance-gap-closure` / T09 |
| X3d | 见 §5 X3d | 本次纳入 | `acceptance-gap-closure` / T10 |
| X4 | 最终运行与验收报告 | 本次纳入 | 见子项 |
| X4a | 见 §5 X4a | 本次纳入 | `acceptance-gap-closure` / T10 |
| X4b | 见 §5 X4b | 本次纳入 | `acceptance-gap-closure` / T10 |
| X4c | 见 §5 X4c | 本次纳入 | `acceptance-gap-closure` / T10 |
| X4d | 见 §5 X4d | 本次纳入 | `acceptance-gap-closure` / T10 |
| X4e | 见 §5 X4e | 本次纳入 | `acceptance-gap-closure` / T10 |

> **原理上限登记**：`输入不可枚举`（触发条件 = 源材料为散文且 Phase 0 未产出编号清单）；`源材料自身不完整`（触发条件 = 外部报告漏项，本判据只保证不丢已发现的条目）。
