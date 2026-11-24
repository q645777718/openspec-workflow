# 验收样本集 · order-export-dogfood

## 等价类

| EQ | 描述 | 样本 |
|----|------|------|
| EQ-FILTER | 同租户同状态 | G-OE-FILTER |
| EQ-TENANT | 跨租户 | B-OE-FILTER |
| EQ-FIELD | 固定列 / 未知列 | G-OE-FIELD / B-OE-FIELD |
| EQ-ENC | BOM / 公式注入 | G-OE-ENC / B-OE-ENC |
| EQ-PII | 有权限 / 无权限 | G-OE-PII / B-OE-PII |
| EQ-CAP | 100k 边界 / 100001 超限 | G-OE-CAP / B-OE-CAP |
| EQ-FAIL | deadline 内 / 超时 | G-OE-FAIL / B-OE-FAIL |
| EQ-CONC | 5 路 / 第 6 路 | G-OE-CONC / B-OE-CONC |
| EQ-AUDIT | 审计字段 / 无 PII 正文 | G-OE-AUDIT / B-OE-AUDIT |
| EQ-STALE | 新状态 / 旧事件 | G-OE-STALE / B-OE-STALE |

## 双向样本（按 VM ID 成对）

| VM ID | 类型 | ID | 步骤 | 期望 |
|-------|------|----|------|------|
| OE-R1-1 | G- | G-OE-FILTER | 同租户 + status=paid | 仅该租户 paid 行 |
| OE-R1-1 | B- | B-OE-FILTER | filter 含他租户 / 错状态 | 0 行 |
| OE-R2-1 | G- | G-OE-FIELD | 固定 5 列 | 列头恰好 5 列 |
| OE-R2-1 | B- | B-OE-FIELD | 未知列 secret | 400 |
| OE-R3-1 | G- | G-OE-ENC | 普通单元格 | UTF-8 BOM 开头 |
| OE-R3-1 | B- | B-OE-ENC | `=SUM(A1:A2)` | 前缀 `'` 转义 |
| OE-R4-1 | G- | G-OE-PII | 有 PII 权限 | 含 phone 明文 |
| OE-R4-1 | B- | B-OE-PII | 无 PII 权限 | 403 |
| OE-R5-1 | G- | G-OE-CAP | 100000 行 | 成功 |
| OE-R5-1 | B- | B-OE-CAP | 100001 行 | 413 |
| OE-R6-1 | G- | G-OE-FAIL | deadline 内 | 成功 |
| OE-R6-1 | B- | B-OE-FAIL | 31s | 408 |
| OE-R7-1 | G- | G-OE-CONC | 5 路并发 | 全获取 |
| OE-R7-1 | B- | B-OE-CONC | 第 6 路 | 拒绝 |
| OE-R8-1 | G- | G-OE-AUDIT | 审计条目 | 字段齐 |
| OE-R8-1 | B- | B-OE-AUDIT | 审计字符串 | 无手机号 |
| OE-R6-1 | G- | G-OE-STALE | 新版本事件 | 状态更新 |
| OE-R6-1 | B- | B-OE-STALE | 旧版本事件 | 状态保持 |

## 边界类

| 边界 | 覆盖 |
|------|------|
| 空与缺失 | tenant 空 ⇒ 400；空 status ⇒ 该租户全量 |
| 边界值 | 恰好 100000 行成功 |
| 越界与超限 | 100001 行 413 |
| 非法与畸形 | 未知列 400；非数字金额 400 |
| 重复与乱序 | 旧版本状态不回退 |
| 失败注入 | deadline 408 |
| 并发与幂等 | 每租户 5 路 |
| 清洁上下文 | N/A：无会话态 |
| 耦合链路 | N/A：无跨存储/中间件 |
| 量级阶梯 | N/A：只做容量门禁，不做性能阶梯 |

## 可证伪证据

- `evidence/test-results.md`：19 个测试全 pass。
- `evidence/mutation/mutation-out.txt`：去掉版本守卫后 T-STALE 变红。

## AS 索引

| AS-id | 陈述 |
|-------|------|
| AS-FILTER-01 | 筛选与租户隔离 |
| AS-FIELD-01 | 固定列 schema |
| AS-ENC-01 | BOM 与公式转义 |
| AS-PII-01 | PII 权限 |
| AS-CAP-01 | 容量门禁 |
| AS-FAIL-01 | 超时 408 |
| AS-CONC-01 | 并发信号量 |
| AS-AUDIT-01 | 审计脱敏 |
| AS-STALE-01 | 状态版本单调 |

## 指针

表体权威 = `test-strategy.md` 的 §4′/§4″；本文件只承载样本 ID 与期望。
