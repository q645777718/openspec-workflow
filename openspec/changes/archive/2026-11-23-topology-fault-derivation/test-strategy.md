# Test Strategy: topology-fault-derivation

**Change**: `topology-fault-derivation`
**Owner**: testing-integration
**范围权威**: acceptance-samples / equivalence-inventory

## 1. 风险分层（高/中/低）与依据

| 风险项 | 层级 | 依据 |
|--------|------|------|
| 故障推导表缺失导致并发路径假绿 | 高 | 指令 C：缺 §4′ 则下游无机械抓住面 |
| 断言使用 flaky 禁语 | 中 | verify 显式禁「线程刚好醒来」 |
| revision 未同步 | 中 | 运行时死文档 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 高 | L1 | 形状核 + selftest 突变即可证伪 |
| 中 | L1 | 同左 |
| 低 | L1 | 文档齐套 |

## 3. 功能测试范围

覆盖：`fault-derivation` 子命令、模板 §4′/§4″、命令表接线、selftest 三负样本。  
不测：Temporal、真实 MQ/多实例部署。

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

| 类别 | 是否适用 | 范围与方法 |
|------|----------|------------|
| 性能 | 否 | N/A：无运行时热点路径 |
| 安全 | 否 | N/A：无鉴权面 |
| a11y | 否 | N/A：无 UI |
| 契约 | 是 | execution-contract 落地集与 G3 并集 |
| 故障注入 | 是 | selftest 对 test-strategy 的三种突变 |

## 4′. 结构性风险 → 用例 → 断言（故障推导）

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |
|---------|----------|------------------------------|------------|--------------------|---------------|-------------|------------|
| S1 | 时间边界（截止前 / 恰好 / 后） | templates/test-strategy.md §4′ + verify `_FAULT_FLAKY`；selftest 注入可控夹具时钟语义 | T-FD-1 / T-FD-2 | `fault-derivation --strict` 对缺 S1/非法断言 FAIL；好样本 PASS | L1 | selftest 临时目录 | AS-FD-1 |
| S2 | 跨节点乱序（新会话先完成、旧事件后到） | 未触发: 本 change 无跨节点事件总线或会话乱序路径 | — | — | L1 | — | N/A: 未触发 |
| S3 | 重复投递与并发 | 未触发: 无 MQ 投递语义实现 | — | — | L1 | — | N/A: 未触发 |
| S4 | 部分成功后崩溃 / 重放 | selftest 连续写三坏夹具再断言；部分文件写入失败须可观测 | T-FD-3 | selftest 输出含三负样本「抓住」且退出码 0 | L1 | selftest | AS-FD-2 |
| S5 | 极端负载与恢复（积压） | 未触发: 无积压/限流运行时 | — | — | L1 | — | N/A: 未触发 |
| S6 | 依赖变慢或断连 | 未触发: 无外部依赖超时路径 | — | — | L1 | — | N/A: 未触发 |
| S7 | 多实例共享状态 | 未触发: 单进程 verify；无多实例共享可变状态 | — | — | L1 | — | N/A: 未触发 |

## 4″. 反向验证

| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |
|------------------------|-----------------|-------------------------|------------------------|
| 删已触发 S1 行 | T-FD-1 | `python3 scripts/verify.py selftest` → 「删已触发 S1 → fault-derivation FAIL」抓住；见 evidence/fault/selftest-catch.txt | 抓住 |
| 断言改为「线程刚好醒来后方法返回成功」 | T-FD-2 | 同命令 → 「断言写线程刚好醒来 → fault-derivation FAIL」抓住 | 抓住 |
| §4″ 结论改为「未抓住」 | T-FD-3 | 同命令 → 「§4″ 结论未抓住 → fault-derivation FAIL」抓住 | 抓住 |

## 4‴. 双向样本（VM → G/B）

> 每个新增/修改的验证项必须成对给出必过与必失败样本；证据均为可复跑命令。

| VM ID | 必过样本（G-） | 必失败样本（B-） | 证据命令 |
|-------|----------------|------------------|----------|
| FD-R1-1 | G-FD-R1-1：七行齐 + 标准表头 → PASS | B-FD-R1-1：删已触发 S1 → FAIL | `python3 scripts/verify.py fault-derivation --change topology-fault-derivation --strict`；`python3 scripts/verify.py selftest` |
| FD-R2-1 | G-FD-R2-1：可观察断言 → PASS | B-FD-R2-1：断言写「线程刚好醒来」→ FAIL | `python3 scripts/verify.py selftest` |
| FD-R3-1 | G-FD-R3-1：反向结论「抓住」→ PASS | B-FD-R3-1：反向结论「未抓住」→ FAIL | `python3 scripts/verify.py selftest` |
| FD-R4-1 | G-FD-R4-1：命令表 42/42 → PASS | B-FD-R4-1：自测删命令表行 → commands FAIL | `python3 scripts/verify.py commands`；`python3 scripts/verify.py selftest` |
| FD-R4-2 | G-FD-R4-2：缺表非 strict → PASS + 警告 | B-FD-R4-2：同一缺口 strict → FAIL | `python3 scripts/verify.py selftest` |
| FD-R4-3 | G-FD-R4-3：副本 revision 对齐 → PASS | B-FD-R4-3：自测篡改副本标记 → revision FAIL | `python3 scripts/verify.py revision`；`python3 scripts/verify.py selftest` |

## 4⁗. 既有验证项缺口登记

无。本 change 的 FD-R1-1…FD-R4-3 均为新增或本次修改的验证项，已在上表成对给样；既有 `commands` / `revision` 自测负样本保持有效。

## 5. 覆盖率 / 变异 / 属性 / CI / flaky

### 5.1 覆盖率门槛
无硬门槛 + 理由：规则集 change，以 selftest/命令差集为验收。

### 5.2 变异测试
selftest 三负样本即变异；见 §4″。

### 5.3 属性测试
N/A + 理由：无属性测试框架接入。

### 5.4 CI
本地/门禁：`python3 scripts/verify.py --change topology-fault-derivation all`；产物 `evidence/verify-all.txt`。

### 5.5 flaky 策略
禁止断言含「线程刚好醒来」；selftest 失败不得静默重试掩盖。

## 6. flaky 策略（摘要指针）

见 §5.5。

## 7. 测试数据策略

selftest 在临时目录种子夹具；测毕丢弃；不持久化密钥。
