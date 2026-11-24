# 等价类清单 · topology-fault-derivation

| EQ | 叶子 | 映射样本 |
|----|------|----------|
| EQ-OK | 完整七行 + 标准表头 + 反向抓住 | G-FD-R1-1 / G-FD-R2-1 / G-FD-R3-1 |
| EQ-MISS | 缺触发行动（删 S1） | B-FD-R1-1 |
| EQ-FLAKY | 断言含 flaky 禁语 | B-FD-R2-1 |
| EQ-NOT-CAUGHT | 反向结论未抓住 | B-FD-R3-1 |
| EQ-WIRE | 命令表漏行 | B-FD-R4-1 |
| EQ-REV | 运行时副本 revision 不一致 | B-FD-R4-3 |

## 样本索引（与 acceptance-samples.md 一一对应）

| 样本 ID | VM ID | EQ | 类型 |
|---------|-------|----|------|
| G-FD-R1-1 | FD-R1-1 | EQ-OK | G- |
| B-FD-R1-1 | FD-R1-1 | EQ-MISS | B- |
| G-FD-R2-1 | FD-R2-1 | EQ-OK | G- |
| B-FD-R2-1 | FD-R2-1 | EQ-FLAKY | B- |
| G-FD-R3-1 | FD-R3-1 | EQ-OK | G- |
| B-FD-R3-1 | FD-R3-1 | EQ-NOT-CAUGHT | B- |
| G-FD-R4-1 | FD-R4-1 | EQ-OK | G- |
| B-FD-R4-1 | FD-R4-1 | EQ-WIRE | B- |
| G-FD-R4-2 | FD-R4-2 | EQ-OK | G- |
| B-FD-R4-2 | FD-R4-2 | EQ-MISS | B- |
| G-FD-R4-3 | FD-R4-3 | EQ-OK | G- |
| B-FD-R4-3 | FD-R4-3 | EQ-REV | B- |

## 十类边界处置（test-quality R1）

> 本 change 无新增/修改的目标应用 seam；下列按类逐一处置，不适用类给出理由，适用类给出样本。

| # | 边界类 | 适用性 | 处置 / 样本 |
|---|--------|--------|-------------|
| 1 | 空与缺失 | 适用 | 缺七信号表：B-FD-R1-1（严格模式 FAIL；非 strict 警告） |
| 2 | 边界值 | N/A | 无目标应用的数值上下限；规则集只校验枚举与列数 |
| 3 | 越界与超限 | 适用 | 层次写 L4 等非法枚举由 FD-R1-1 校验路径覆盖；B-FD-R1-1 的变异同源 |
| 4 | 非法与畸形 | 适用 | 畸形表头/缺列：B-FD-R1-1；表头按 Markdown 语义跳过 |
| 5 | 重复与乱序 | N/A | 校验器为无状态纯函数，无幂等/乱序语义 |
| 6 | 失败注入 | N/A | 无下游依赖；自测变异属测试手段而非目标失败注入 |
| 7 | 并发与幂等 | N/A | 单进程无共享可变状态 |
| 8 | 清洁上下文 | N/A | 无会话态、共享夹具或多窗口 |
| 9 | 耦合链路 | N/A | 无跨存储/中间件/双链路 |
| 10 | 量级阶梯 | N/A | 未声明容量/并发标称值 N |

## 活库勾选（漏测探针活库）

> 活库 = `docs/testing/missed-test-probes.md`。逐条处置，未勾选不得静默跳过。

| 探针 ID | 适用信号 | 本 change 处置 | 证据 / 理由 |
|---------|----------|----------------|-------------|
| P-CLEAN-CTX | 有会话态、共享夹具、多窗口 | N/A: 无会话态或多窗口测试面 | 规则集校验器为无状态单进程 |
| P-COUPLE-FAIL | 声明跨存储/中间件/双链路 | N/A: 无跨存储或中间件耦合 | design 的 Seam 影响面为 N/A |
| P-SCALE-LADDER | 规约/QAS 写出容量/并发 N | N/A: 未声明容量或并发标称值 | 无运行时 SLO |
| P-AS-LAZY-CLASS | 任意含验收样本的 change | 已勾选：四个 REQ 各有 G/B 对偶，未用「每类仅 1 条」凑数 | 上方样本索引共 12 条 |
