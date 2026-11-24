# Test Strategy: order-export-dogfood

**Change**: `order-export-dogfood`
**Owner**: testing-integration
**范围权威**: clarify 决策账本 + coverage-matrix + ADR-0001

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
| 高 | L2 + L3 | L2 权限/租户/注入/行数门禁；L3 经 BFF 真实下载抽检 |
| 中 | L2 | 筛选等价、schema 头、超时映射 |
| 低 | L1 | 信号量单元、纯函数转义 |

## 3. 功能测试范围

覆盖：筛选等价（REQ-FILTER）、固定列集（REQ-FIELD）、UTF-8 BOM 与转义（REQ-ENCODE）、权限与 PII（REQ-PII）、容量门禁（REQ-CAP）、失败码（REQ-FAIL）、并发 429（REQ-CONC）、审计（REQ-AUDIT）。  
不测：Excel 样式、定时导出、跨租户、自定义列（非目标 / rejected OQ6）。

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

| 类别 | 是否适用 | 范围与方法 |
|------|----------|------------|
| 性能 | 是 | 100k 夹具 P95≤30s；命令见 coverage REQ-CAP |
| 安全 | 是 | 租户隔离、PII 省略、公式注入、越权 403 |
| a11y | 否 | 导出主路径为文件下载，无新复杂控件；理由：非目标 UI 重构 |
| 契约 | 是 | OpenAPI：`POST /api/orders/export` 状态码与 `Content-Type`；schema 头 `X-Export-Schema` |
| 故障注入 | 是 | 副本超时、客户端断开、信号量打满 |

## 4′. 结构性风险 → 用例 → 断言（故障推导）

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |
|---------|----------|------------------------------|------------|--------------------|---------------|-------------|------------|
| S1 | 时间边界（截止前 / 恰好 / 后） | `export_csv` 的可注入 clock 与 30s deadline | T-FAIL-01 | 超过 deadline 返回 408 且不产出 CSV | L1 | unittest + FakeClock | AS-FAIL-01 |
| S2 | 跨节点乱序（新会话先完成、旧事件后到） | 未触发: 无跨节点会话总线 | — | — | L1 | — | N/A: 未触发 |
| S3 | 重复投递与并发 | 状态事件按版本单调；租户并发信号量 | T-STALE / T-CONC-01 | 旧版本事件后状态仍为 paid；第 6 路拒绝 | L1 | unittest | AS-STALE-01 / AS-CONC-01 |
| S4 | 部分成功后崩溃 / 重放 | 未触发: 纯内存同步生成，无部分写入 | — | — | L1 | — | N/A: 未触发 |
| S5 | 极端负载与恢复（积压） | 未触发: 无队列/积压 | — | — | L1 | — | N/A: 未触发 |
| S6 | 依赖变慢或断连 | 未触发: 无外部依赖 | — | — | L1 | — | N/A: 未触发 |
| S7 | 多实例共享状态 | 未触发: 单进程模块，无共享可变状态 | — | — | L1 | — | N/A: 未触发 |

## 4″. 反向验证

| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |
|------------------------|-----------------|-------------------------|------------------------|
| 去掉状态版本单调守卫（旧状态可覆盖新状态） | T-STALE | `python3 scripts/dogfood-order-export-mutation.py` → `test_stale_status_does_not_overwrite_new` FAIL（'pending' != 'paid'）；见 evidence/mutation/mutation-out.txt | 抓住 |

## 4‴. 双向样本（VM → G/B）

| VM ID | 必过样本（G-） | 必失败样本（B-） | 证据命令 |
|-------|----------------|------------------|----------|
| OE-R1-1 | G-OE-FILTER：同租户同状态 | B-OE-FILTER：跨租户/错状态 0 行 | `python3 -m unittest ... -k filter` |
| OE-R2-1 | G-OE-FIELD：固定列 | B-OE-FIELD：未知列 400 | `... -k unknown_field` |
| OE-R3-1 | G-OE-ENC：BOM + 正常单元格 | B-OE-ENC：公式注入被转义 | `... -k csv_bom` |
| OE-R4-1 | G-OE-PII：有权限明文 | B-OE-PII：无权限 403 | `... -k pii` |
| OE-R5-1 | G-OE-CAP：100k 内成功 | B-OE-CAP：100001 行 413 | `... -k row_cap` |
| OE-R6-1 | G-OE-FAIL：deadline 内成功 | B-OE-FAIL：超时 408 | `... -k deadline` |
| OE-R7-1 | G-OE-CONC：5 路占用 | B-OE-CONC：第 6 路拒绝 | `... -k semaphore` |
| OE-R8-1 | G-OE-AUDIT：审计字段齐 | B-OE-AUDIT：审计无 PII 正文 | `... -k audit` |

## 4⁗. 既有验证项缺口登记

无。本 change 新增验证项均已成对给样；既有流水线验证项不追溯，触发条件 = 其下次被修改。

## 5. 覆盖率/变异/契约门槛

- 导出核心包（filter 解析、列投影、CSV 转义、行数门禁）行覆盖 ≥80%
- 不对 Controller 强行变异测试；CSV 转义纯函数建议变异或表驱动穷举前缀 `= + - @`
- 契约：consumer（Admin Web）与 provider（Export API）对 403/413/429/200+csv 契约测试必须绿
- 无全仓变异硬门槛；理由：样例范围仅导出切片

## 6. flaky 策略

- 性能用例允许 1 次重试；连续失败 ⇒ 记 gap，不标 pass
- 禁止「sleep 后期望」作为唯一同步手段；用 Mock 时钟或确定性夹具
- quarantine 须在 coverage-matrix 状态列标 `gap` 并写原因

## 7. 测试数据策略

- 合成租户 T-A / T-B；T-A 含 100k 行夹具与含 `=` 前缀的恶意商品名
- PII 字段仅出现在受控夹具；CI 日志禁止打印全文手机号
- 数据生命周期：测试容器启动时 seed，结束销毁；不进共享 staging 真人数据
