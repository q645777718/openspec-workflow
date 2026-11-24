# Test Strategy: verify-summary-not-evaluated

**Change**: `verify-summary-not-evaluated`
**Owner**: testing-integration
**范围权威**: clarify 决策账本 + coverage-matrix

## 1. 风险分层（高/中/低）与依据

| 风险项 | 层级 | 依据 |
|--------|------|------|
| 空组/全 SKIP 仍被打印成「业务门禁通过」 | 高 | 本 change 要修的原始缺陷 |
| FAIL 与未评估并存时被未评估掩盖 | 高 | 退出码优先级错误会放行失败 |
| 文本与 JSON 返回码分叉 | 高 | 自动化消费 JSON，分叉即误判 |
| 既有 per-check 判定被顺手改坏 | 中 | 改动集中在 Report，容易越界 |
| 命令表被新增子命令破坏 | 中 | REQ-GUARD 硬约束 |
| 空闲态接线漂移延迟暴露 | 中 | 业务检查收敛为 SKIP 的副作用 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 高 | L1 | 纯内存 Report 夹具 + selftest 断言行 |
| 中 | L1 + L2 | 命令表核对、活动态 `all` 全量 |
| 低 | L1 | 既有 selftest 全绿回归 |

## 3. 功能测试范围

覆盖：分组三态（REQ-TRI）、未评估语义（REQ-NEV）、退出码与优先序（REQ-EXIT）、JSON 对齐（REQ-JSON）、量具自证（REQ-SELF）、文档与副本（REQ-DOC/REQ-COPY）、既有判定不变（REQ-GUARD）。

不测：CI 工作流文件（Non-Goal X9）、G0–G5 分级（不变）。

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

| 类别 | 是否适用 | 范围与方法 |
|------|----------|------------|
| 性能 | 是 | 汇总为常量级遍历；selftest 运行时间与改动前同级 |
| 安全 | 是 | 不执行被检查内容；无网络输入 |
| a11y | 否 | 理由：CLI 文本输出，无 GUI |
| 契约 | 是 | JSON 既有键不变，只新增 overall/segments |
| 故障注入 | 是 | 构造空组/全 SKIP/FAIL 三类夹具 |

## 4′. 结构性风险 → 用例 → 断言（故障推导）

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |
|---------|----------|------------------------------|------------|--------------------|---------------|-------------|------------|
| S1 | 时间边界（截止前 / 恰好 / 后） | 未触发: 汇总函数无时钟/超时 | — | — | L1 | — | N/A: 无时间语义 |
| S2 | 跨节点乱序（新会话先完成、旧事件后到） | 未触发: 单进程同步执行，无跨节点事件 | — | — | L1 | — | N/A: 无会话总线 |
| S3 | 重复投递与并发 | 同一次运行内可能同时存在 FAIL 与未评估分组 | T-EXIT-01 | 退出码为 1（FAIL 优先）；业务段状态为 fail | L1 | unittest / 纯内存 Report | AS-EXIT-01 |
| S4 | 部分成功后崩溃 / 重放 | 未触发: 无持久化/无部分写入 | — | — | L1 | — | N/A: 无状态写入 |
| S5 | 极端负载与恢复（积压） | 未触发: 汇总为常量级遍历，无队列 | — | — | L1 | — | N/A: 无积压面 |
| S6 | 依赖变慢或断连 | 未触发: 无外部依赖 | — | — | L1 | — | N/A: 无外部调用 |
| S7 | 多实例共享状态 | 未触发: Report 为单次运行内存对象 | — | — | L1 | — | N/A: 无共享状态 |

## 4″. 反向验证

| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |
|------------------------|-----------------|-------------------------|------------------------|
| 关掉「空组/全 SKIP ⇒ NOT EVALUATED」分支（把未评估组当 pass） | T-NEV-01 / T-EXIT-01 | `python3 scripts/mutation-verify-summary.py` → 变异运行退出 1，脚本打印 MUTATION CAUGHT；见 evidence/gates/mutation.txt | 抓住 |

## 4‴. 双向样本（VM → G/B）

| VM ID | 必过样本（G-） | 必失败样本（B-） | 证据命令 |
|-------|----------------|------------------|----------|
| VH-R1-1 | G-VH-R1-1：两组 pass → 0 | B-VH-R1-1：业务 FAIL → 1 | `python3 scripts/verify.py selftest` |
| VH-R2-1 | G-VH-R2-1：selftest 全绿 | B-VH-R2-1：变异后 selftest 红 | `python3 scripts/mutation-verify-summary.py` |
| VH-R3-1 | G-VH-R3-1：证据齐 → PASS | B-VH-R3-1：缺证据 → FAIL | selftest 缺证据夹具 |
| VH-R4-1 | G-VH-R4-1：绑定一致 → PASS | B-VH-R4-1：改证据 → drift | selftest G3 哈希夹具 |
| VH-R5-1 | G-VH-R5-1：仅进度 → 哈希不变 | B-VH-R5-1：改证据 → 哈希变 | selftest G3 夹具 |
| VH-R6-1 | G-VH-R6-1：指定 A 不受 B 影响 | B-VH-R6-1：未指定时 B 使总跑失败 | selftest 隔离夹具 |
| VH-R7-1 | G-VH-R7-1：两组 pass 标签 | B-VH-R7-1：业务 fail 标签 | `python3 scripts/verify.py selftest` |
| VH-R8-1 | G-VH-R8-1：空组 NOT EVALUATED | B-VH-R8-1：空组被当 pass | `python3 scripts/verify.py all` |
| VJ-R1-1 | G-VJ-R1-1：JSON 字段齐 | B-VJ-R1-1：删 segments | `python3 scripts/verify.py all --json` |
| VJ-R1-2 | G-VJ-R1-2：change_filter 正确 | B-VJ-R1-2：未知名 FAIL | `python3 scripts/verify.py all --json --change …` |
| VJ-R2-1 | G-VJ-R2-1：文本/JSON 同码 | B-VJ-R2-1：两出口分叉 | `python3 scripts/verify.py all --json` |
| VJ-R2-2 | G-VJ-R2-2：未知 change → 1 | B-VJ-R2-2：未知 change 被当 0 | `python3 scripts/verify.py all --json --change no-such-change` |

## 4⁗. 既有验证项缺口登记

无。本 change 新增验证项均成对给样；既有流水线验证项不追溯，触发条件 = 其下次被修改。

## 5. 覆盖率/变异/契约门槛

- 分组三态三条分支（fail / not_evaluated / pass）均被 selftest 夹具覆盖。
- 定向变异：关掉未评估分支后 selftest 必须变红。
- 契约：`--json` 既有键保持，新增 overall/segments。

## 6. flaky 策略

- 纯内存夹具，无 sleep、无网络、无随机。
- selftest 必须在同一命令内可复现；不允许依赖本地活动 change 名称。

## 7. 测试数据策略

- 夹具全部在内存构造（`Report` + 检查名），不依赖仓库当前是否有活动 change。
- 干净态验收另跑 `all`，与本策略的内存储夹具解耦。
