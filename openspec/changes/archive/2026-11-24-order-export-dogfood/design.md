# Design · order-export-dogfood

## 0. 设计会话分步（S1–S5）

| Step | 结论 |
|------|------|
| S1 范围 | 参考实现 + 测试 + 变异 + 四判据 + 全流程证据 |
| S2 约束 | Python 标准库；无真实 DB/HTTP；固定列 schema |
| S3 结构 | 纯函数模块 + unittest；无持久化 |
| S4 风险 | PII 越权、公式注入、旧状态覆盖、超额 |
| S5 出口 | AS 与 design 同轮；见 acceptance-samples |

## 候选方案与取舍

| 候选 | 做法 | 决策因素 | 可逆性 | 否决理由 / 改选触发 |
|------|------|----------|--------|----------------------|
| A | 同步流式 CSV（纯函数模块） | 简单、无任务表、权限一次执行 | 可逆 | 采纳。改选触发：>100k 或定时导出 |
| B | 后台任务 + 对象存储 | 可超大、可重试 | 部分 | 否决：样例 ≤100k，任务表/存储成本无收益 |
| C | 前端拼 CSV | 后端改动小 | 难逆 | 否决：PII 进浏览器、难达容量、易越权 |

## 质量属性 / QAS

| QAS ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|--------|------|------|------|------|---------------|
| QAS-PII | 无 PII 权限请求 PII 列 | 拒绝 403，不写出明文 | 0 明文 | 列投影前权限检查 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k pii -v` |
| QAS-CAP | 100001 行 | 413 拒绝，不截断 | 0 静默成功 | 行数门禁 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k row_cap -v` |
| QAS-TIME | 超过 30s deadline | 408，审计 aborted | 超时必拒绝 | 可注入时钟 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k deadline -v` |
| QAS-STALE | 旧版本状态事件 | 保持新状态 | 0 回退 | 版本单调守卫 | `python3 scripts/dogfood-order-export-mutation.py` |

## 架构决策

1. 纯函数 `export_csv` 负责筛选、投影、编码与容量门禁。
2. `apply_status_update` 用版本单调守卫，旧事件不覆盖新状态。
3. 公式注入在 `csv_cell` 统一前缀转义。
4. 审计只写 tenant/actor/row_count/filter_hash/status，不写 PII。

## 结构影响面

N/A — 单模块纯函数，无公共 API、跨进程或新基础设施。理由：参考实现不接真实订单库/HTTP。

## W0 走通骨架

W0 N/A — 本 change 无可部署骨架；最小可运行路径 = `export_csv` 的 happy path 测试。改选触发：接入真实 HTTP/DB 时补 W0。

## 机制如何支撑业务落地

| 业务结果 | 机制 | 验收 |
|----------|------|------|
| 筛选口径一致且不跨租户 | `normalize_filter` + `select_orders` | OE-R1-1 / T-FILTER-01 |
| 敏感列不越权 | `project_fields` 权限检查 | OE-R4-1 / T-PII-01 |
| 容量/失败可解释 | 413/408 + 审计 | OE-R5-1 / T-CAP-01 |
| 乱序事件不回退 | 版本单调守卫 | OE-R6-1 / 变异 T-STALE |
