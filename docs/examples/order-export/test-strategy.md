# Test Strategy: order-export

**Change**: `order-export`（活样例）
**Owner**: testing-integration（样例）
**范围权威**: clarify 决策账本 + coverage-matrix + ADR-0001
**声明台账**: `claims-ledger.md`（逐项 verified / N/A / planned）
**证据**: 真实执行见 `openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/dogfood/` 与 `evidence/perf/`

## 1. 风险分层（高/中/低）与依据

| 风险项 | 层级 | 依据 |
|--------|------|------|
| 租户越权 / 跨租户数据进入 CSV | 高 | 硬约束；合规事故 |
| PII 列在无权限时仍导出 | 高 | 硬约束；clarify Q3 |
| 超额静默截断冒充完整 | 高 | 成功标准完整性 |
| 公式注入（CSV 单元格） | 高 | 假设 A4 / 历史事故 |
| 100k 性能不达标 | 中 | 成功标准；可改选型 B |
| 筛选条件与列表不一致 | 中 | 运营对账信任 |
| 并发槽位耗尽体验差 | 低 | 429 可理解即可 |
| 审计字段缺失 | 中 | 抗抵赖 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 高 | L2 + L3 | L2 权限/租户/注入/行数门禁；**L3 planned**：样例无 BFF/HTTP 层，未做真实下载抽检 |
| 中 | L2 | 筛选等价、schema 头、超时映射（样例以模块级函数覆盖） |
| 低 | L1 | 信号量单元、纯函数转义 |

## 3. 功能测试范围

覆盖：筛选等价（REQ-FILTER）、固定列集（REQ-FIELD）、UTF-8 BOM 与转义（REQ-ENCODE）、权限与 PII（REQ-PII）、容量门禁（REQ-CAP）、失败码（REQ-FAIL）、并发 429（REQ-CONC）、审计（REQ-AUDIT）、100k 基准（REQ-PERF）。
不测：Excel 样式、定时导出、跨租户、自定义列（非目标 / rejected OQ6）。

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

> **填写纪律**：每行状态只能是 `已执行` / `N/A` / `planned`。
> `已执行` 必须给命令或存在的证据文件；`N/A` 必须给理由；`planned` 必须给 owner 与触发条件。
> **禁止**「是否适用 = 是」同时写 `planned`/`N/A`（矛盾）。

| 类别 | 是否适用 | 状态 | 范围与方法 / 证据或理由 |
|------|----------|------|--------------------------|
| 性能（参考实现 100k） | 是 | 已执行 | `python3 scripts/order-export-bench.py --samples 20 --out openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/perf/order-export-100k.json` → 20 样本 P95=0.208598s、max=0.209417s、5.38MB；证据 `openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/perf/order-export-100k.json` |
| 安全（租户/PII/公式注入） | 是 | 已执行 | `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -k pii` / `-k formula` / `-k filter`；证据 `evidence/dogfood/tests-out.txt` |
| a11y | 否 | N/A | 导出主路径为文件下载，样例无界面组件 |
| 契约（模块级） | 是 | 已执行 | 固定列/BOM/编码：`... -k csv_bom`；证据 `evidence/dogfood/tests-out.txt` |
| 契约（HTTP / OpenAPI） | 否 | planned | 样例未接 HTTP 层；owner=testing-integration；触发条件=接入 Export API 或 BFF 时补 OpenAPI 契约测试 |
| 故障注入（deadline / 信号量 / 状态乱序） | 是 | 已执行 | `... -k deadline` / `-k semaphore` / `-k stale_status`；证据 `evidence/dogfood/tests-out.txt` |
| 故障注入（副本超时） | 否 | N/A | 样例无只读副本/远程查询 |
| 故障注入（客户端断开） | 否 | planned | 样例无 HTTP 流式响应；owner=testing-integration；触发条件=接入流式下载时补断连用例 |

## 4′. 结构性风险 → 用例 → 断言（故障推导）

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |
|---------|----------|------------------------------|------------|--------------------|---------------|-------------|------------|
| S1 | 时间边界（截止前 / 恰好 / 后） | 导出 deadline 30s | T-FAIL-01 | 超时 408，不产出 CSV | L1 | unittest + FakeClock | AS-FAIL-01 |
| S2 | 跨节点乱序 | 未触发: 无跨节点会话总线 | — | — | L1 | — | N/A: 未触发 |
| S3 | 重复投递与并发 | 状态事件版本单调；租户并发 ≤5 | T-STALE / T-CONC-01 | 旧事件不回退；第 6 路拒绝 | L1 | unittest | AS-STALE-01 |
| S4 | 部分成功后崩溃 | 未触发: 纯内存同步生成 | — | — | L1 | — | N/A: 未触发 |
| S5 | 极端负载与恢复 | 未触发: 无队列/积压 | — | — | L1 | — | N/A: 未触发 |
| S6 | 依赖变慢或断连 | 未触发: 无外部依赖 | — | — | L1 | — | N/A: 未触发 |
| S7 | 多实例共享状态 | 未触发: 单进程模块 | — | — | L1 | — | N/A: 未触发 |

> 跨进程/共享状态场景由 `acceptance-gap-closure` 的真实 Java 切片承担（`evidence/java/`、`evidence/closed-loop.md`）。

## 4″. 反向验证

| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |
|------------------------|-----------------|-------------------------|------------------------|
| 去掉状态版本守卫 | T-STALE | `python3 scripts/dogfood-order-export-mutation.py` → `test_stale_status_does_not_overwrite_new` FAIL；证据 `evidence/mutation/mutation-out.txt` | 抓住 |

## 5. 覆盖率/变异/契约门槛

- 导出核心包（filter 解析、列投影、CSV 转义、行数门禁）行覆盖 ≥80%
- 不对 Controller 强行变异测试；CSV 转义纯函数建议变异或表驱动穷举前缀 `= + - @`
- **HTTP 契约（403/413/429/200+csv）：planned** —— 样例无 HTTP 层，不得以模块级 `ExportError.code` 冒充 HTTP 契约已验证
- 无全仓变异硬门槛；理由：样例范围仅导出切片

## 6. flaky 策略

- 性能用例允许 1 次重试；连续失败 ⇒ 记 gap，不标 pass
- 禁止「sleep 后期望」作为唯一同步手段；用 Mock 时钟或确定性夹具
- quarantine 须在 coverage-matrix 状态列标 `gap` 并写原因

## 7. 测试数据策略

- 合成租户 T-A / T-B；T-A 含 100k 行夹具与含 `=` 前缀的恶意商品名
- PII 字段仅出现在受控夹具；CI 日志禁止打印全文手机号
- 数据生命周期：测试容器启动时 seed，结束销毁；不进共享 staging 真人数据
