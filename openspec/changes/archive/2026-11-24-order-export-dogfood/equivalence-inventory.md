# 等价类清单 · order-export-dogfood

| EQ | 叶子 | 映射样本 |
|----|------|----------|
| EQ-FILTER | 同租户同状态 | G-OE-FILTER |
| EQ-TENANT | 跨租户/错状态 | B-OE-FILTER |
| EQ-FIELD | 固定列 / 未知列 | G-OE-FIELD / B-OE-FIELD |
| EQ-ENC | BOM / 公式注入 | G-OE-ENC / B-OE-ENC |
| EQ-PII | 有权限 / 无权限 | G-OE-PII / B-OE-PII |
| EQ-CAP | 100000 / 100001 | G-OE-CAP / B-OE-CAP |
| EQ-FAIL | deadline 内 / 超时 | G-OE-FAIL / B-OE-FAIL |
| EQ-CONC | 5 路 / 第 6 路 | G-OE-CONC / B-OE-CONC |
| EQ-AUDIT | 审计字段 / 无 PII | G-OE-AUDIT / B-OE-AUDIT |
| EQ-STALE | 新版本 / 旧版本 | G-OE-STALE / B-OE-STALE |

## 十类边界处置（test-quality R1）

| # | 边界类 | 适用性 | 处置 / 样本 |
|---|--------|--------|-------------|
| 1 | 空与缺失 | 适用 | tenant 空 400；空 status 导出该租户全量 |
| 2 | 边界值 | 适用 | 恰好 100000 行成功 |
| 3 | 越界与超限 | 适用 | 100001 行 413 |
| 4 | 非法与畸形 | 适用 | 未知列 400；非数字金额 400 |
| 5 | 重复与乱序 | 适用 | 旧版本状态不覆盖新状态 |
| 6 | 失败注入 | 适用 | deadline 408 |
| 7 | 并发与幂等 | 适用 | 每租户 5 路，第 6 路拒绝 |
| 8 | 清洁上下文 | N/A | 理由：无会话态/共享夹具 |
| 9 | 耦合链路 | N/A | 理由：无跨存储/中间件 |
| 10 | 量级阶梯 | N/A | 理由：只做容量门禁，不声明性能阶梯；触发条件 = 引入性能 SLO 时 |

## 活库勾选（漏测探针活库）

| 探针 ID | 适用信号 | 本 change 处置 | 证据 / 理由 |
|---------|----------|----------------|-------------|
| P-CLEAN-CTX | 有会话态、共享夹具、多窗口 | N/A: 纯函数测试无会话态 | 每次测试独立构造数据 |
| P-COUPLE-FAIL | 声明跨存储/中间件/双链路 | N/A: 无跨资源依赖 | 参考实现无 DB/MQ |
| P-SCALE-LADDER | 规约/QAS 写出容量/并发 N | 已勾选：100000 边界 + 100001 超限 | T-CAP-01/T-CAP-02 |
| P-AS-LAZY-CLASS | 任意含验收样本的 change | 已勾选：8 个 REQ 均成对给 G/B | 上方样本表 |
