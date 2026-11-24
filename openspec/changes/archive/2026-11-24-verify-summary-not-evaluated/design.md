# Design · verify-summary-not-evaluated

## 0. 设计会话分步（S1–S5）

| Step | 结论 |
|------|------|
| S1 范围 | 只改汇总出口（分组三态 / 退出码 / JSON）与空闲态业务检查 |
| S2 约束 | 标准库；不改 per-check 判定；不加子命令 |
| S3 结构 | `Report._segment` 单一判定源；`exit_code` 被文本与 JSON 共用 |
| S4 风险 | 既有 CI 误解退出码；分组判定与 per-check 计数混淆 |
| S5 出口 | AS 与 design 同轮；见 acceptance-samples |

## 候选方案与取舍

| 候选 | 做法 | 决策因素 | 可逆性 | 否决理由 / 改选触发 |
|------|------|----------|--------|----------------------|
| A | Report 内新增 `_segment` + `exit_code`，文本与 JSON 共用 | 单一判定源；改动集中；可逆 | 可逆 | 采纳。改选触发：需要跨语言复用判定时抽公共库 |
| B | 在各输出出口各自计算三态 | 不改 Report 结构 | 可逆 | 否决：两处判定易分叉，违反 REQ-JSON 同语义 |
| C | 新增独立汇总模块/子命令 | 关注点分离 | 部分 | 否决：新增子命令破坏 42/42，超范围 |

## 质量属性 / QAS

| QAS ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|--------|------|------|------|------|---------------|
| QAS-TRI | 空组或全 SKIP | 该组判 not_evaluated | 0 假 pass | `_segment` 先看 FAIL 再看 evaluated | `python3 scripts/verify.py selftest`（分组三态断言行） |
| QAS-EXIT | FAIL 与未评估并存 | 退出 1（FAIL 优先） | 退出码唯一 | `exit_code()` 顺序：fail → not_evaluated → pass | `python3 scripts/verify.py selftest`（业务 FAIL 夹具） |
| QAS-JSON | `--json` 与文本同输入 | 返回码与 overall 一致 | 0 分叉 | 两出口共用 `exit_code()` | `python3 scripts/verify.py all --json` |
| QAS-GUARD | 既有检查清单不变 | per-check 状态与命令表保持 | 42/42 | 不改 ALL_CHECKS / ADVISORY 语义 | `python3 scripts/verify.py commands` |

## 架构决策

1. 分组判定只写在 `Report._segment`；`print_summary` 与 `json_payload` 都读它。
2. 退出码只写在 `Report.exit_code`；`emit_json` 与 `print_summary` 都返回它。
3. 分组状态判定顺序固定为：有 FAIL ⇒ fail；无非 SKIP ⇒ not_evaluated；否则 pass。
4. 无活动 change 时，业务段不得有适用检查（0 个非跳过）。
5. 分段归属：`closed-loop` / `refactor-log` / `human-brief` / `constituent-depth` / `business-landing` 在活动态归业务段（证据类判据不能被挤出「业务门禁通过」）；无活动 change 时同一检查只核仓库接线，以 `<name>-wiring` 归 OpenSpec 段。`standards` 恒为仓库级，归 OpenSpec 段。

## 结构影响面

N/A — 改动限于单文件的汇总函数与 7 个既有检查的空闲态分支，无公共 API、无部署形态变化。理由：纯标准库、单进程。

## W0 走通骨架

W0 N/A — 无可部署骨架；最小可运行路径 = 空组 / 全 SKIP / FAIL 三个夹具直接构造 Report 并断言退出码。改选触发：引入跨进程汇总服务时补 W0。

## 机制如何支撑业务落地

| 业务结果 | 机制 | 验收 |
|----------|------|------|
| 空组不再被读成业务通过 | `_segment` 的 not_evaluated 分支 | VS-R8-1 / T-NEV-01 |
| CI 能区分未评估与失败 | `exit_code()` 的 fail 优先顺序 | VS-R1-1 / T-EXIT-01 |
| 机器摘要可消费三态 | `json_payload` 的 overall + segments | VS-R8-1 / T-JSON-01 |
| 既有门禁判定不被改坏 | 不改 ALL_CHECKS 与 ADVISORY strict | VS-R2-1 / T-GUARD-01 |
