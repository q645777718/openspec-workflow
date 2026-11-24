# 样例：订单导出（order-export）

本目录用「运营在订单列表筛选后导出 CSV」把能力补全模板填满，供对照与套用。  
**已由 Change E（`order-export-dogfood`）升级为真实 change**：可运行参考实现 + 20 个 unittest（含 100k 基准）+ 定向变异 + 四判据证据。本目录保留填写示范与导航；真实执行证据见该 change。

- 狗粮归档：[`openspec/changes/archive/2026-11-24-order-export-dogfood/`](../../../openspec/changes/archive/2026-11-24-order-export-dogfood/)
- 自检：`python3 scripts/verify.py all`（归档后活动扫描为 0，历史证据见上方归档）

## 场景一句话

运营在订单列表按条件筛选后，导出当前筛选结果为 CSV；目标 10 万行内 30 秒完成；禁止越权读取 PII；本样例不做 Excel 样式、不做定时导出、不做跨租户。

## 哪些是用户确认 vs 假设

| 类别 | 内容 | 标记 |
|------|------|------|
| 用户确认 | 谁=运营；场景=列表筛选后导出；成功标准=≤10万行 / ≤30s；无越权 PII | clarify §0「来源=用户」 |
| 用户确认 | 非目标：Excel 样式 / 定时导出 / 跨租户 | clarify §0 |
| 用户确认 | 选型采纳同步流式（候选 A）；见决策账本 D1、ADR-0001 | 用户拍板（样例中模拟） |
| 假设 | 订单库只读副本可支撑流式扫描；峰值并发导出 ≤5 | assumptions A1–A2 |
| 假设 | 手机号/地址属 PII，导出需 `order:export:pii` 权限 | assumptions A3 |
| 假设 | CSV UTF-8 + BOM；单元格公式注入需前缀转义 | assumptions A4 |

## 文件地图

| 文件 | 作用 |
|------|------|
| `clarify.md` | 需求画像、REQ 条目、方向锚、覆盖网格（含适用性）、问题卡、假设、决策账本、DoR |
| `requirement-trace.md` | REQ→设计/任务/AS/证据追溯（G2 样例；G3 应用 `evidence/` 副本） |
| `assumptions.md` | 独立假设台账（与 clarify §4 对齐） |
| `open-questions.md` | 未决/已答问题（与问题卡对齐） |
| `selection-matrix.md` | A 同步流式 / B 后台任务 / C 前端导出 |
| `architecture.md` | C4、时序、一致性、失败、安全、容量、可观测、CSV 生命周期 |
| `test-strategy.md` | 风险分层 + §4′ 七信号 + §4″ 反向验证（口径与 Change E 一致） |
| `coverage-matrix.md` | 需求↔测试↔证据；状态已由 Change E 从 planned 升为 passing |
| `standards/java.md` | 本样例 Java 分层与禁止项（非通用空壳） |
| `review-checklist-java.md` | 对照本样例的审查行 |
| `adr/0001-order-export.md` | 选型 ADR（同步流式） |
| `examples/order_export/order_export.py` | Change E 的可运行参考实现（非生产代码） |
| `examples/order_export/tests/test_order_export.py` | 20 个 unittest（含 100k P95） |
| `scripts/dogfood-order-export-mutation.py` | 定向变异：去掉状态版本守卫，指定用例变红 |

## 如何套到自己的需求

1. 复制本目录结构到你的 change（或按仓库约定拆到活动 change 目录与其 `evidence/`）。
2. 先改 `clarify.md` §0 方向锚（谁/成功标准/非目标/硬约束），再扫 §2 网格，把 Missing 全部处置。
3. 高影响问题用问题卡关闭；假设写入 `assumptions.md` 并给验证方式。
4. 有多方案时填 `selection-matrix.md`，结论落 ADR，并与 `architecture.md` 同一选型。
5. 用 `coverage-matrix.md` 挂负样本与证据；本样例状态已为 passing，真实 change 仍须把命令+输出落到活动 change 的 `evidence/coverage-matrix.md`（若需进 G3）。
6. Java 项目把 `standards/java.md` / `review-checklist-java.md` 改成你们模块的真实层名与命令。

## 关键决策（速览）

- **范围**：当前筛选结果导出 CSV；非目标如上。
- **容量**：≤100_000 行 / ≤30s；超额拒绝并提示缩小筛选。
- **权限**：租户隔离 + 字段级 ACL；PII 列需显式权限。
- **选型**：**同步流式 CSV（A）**；见 `selection-matrix.md` 与 ADR-0001。
