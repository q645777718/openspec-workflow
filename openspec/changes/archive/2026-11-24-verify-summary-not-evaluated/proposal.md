# Proposal: verify-summary-not-evaluated

**Change**: `verify-summary-not-evaluated`
**范围权威**: 用户修复指令（分组三态 / 空组不得假 pass / JSON 同语义 / 文档与副本同步）
**前置**: A–E 五能力已归档；本 change 修复校验器汇总出口的「空组假 pass」

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | 业务段全 SKIP 或为空时，汇总把「无对象可验」打印成「业务门禁通过」并退出 0 |
| 交付 | 分组三态（pass / fail / not_evaluated）+ 退出码 0/1/2 + JSON segments + 量具自证用例 |
| 不做 | 不改 per-check 判定、不加 CLI 子命令、不改 G0–G5 分级、不引入 WARN |
| 人读 brief | `human-brief.md`（与 design 同轮） |

## 1. Problem Statement

`verify.py all` 的汇总出口只看「段内有没有 FAIL」。段为空或全部 SKIP 时，`fails=[]`，于是打印 `「业务门禁通过」: pass` 并退出 0。干净克隆没有活动 change，业务段本就没有适用检查，却被读成「业务门禁通过」；JSON 也只有总计数，无法区分「通过」与「未评估」。这把「无对象可验」误报成「验收通过」，与校验器自身的诚实性纪律冲突。

## 2. Proposed Solution

- 引入**分组级三态**：`pass`（至少 1 个非 SKIP 且 0 FAIL）/ `fail`（至少 1 FAIL）/ `not_evaluated`（0 个非 SKIP）。
- 退出码改为 `0`（两组皆 pass）/ `1`（任一 FAIL，优先于未评估）/ `2`（无 FAIL 但至少一组未评估）。
- 人类输出对未评估组打印 `NOT EVALUATED（0 项适用检查；N 项 SKIP）`。
- JSON 增加 `overall` 与 `segments.{openspec,business}`（status / 计数 / failed_checks / skipped_checks），返回码与文本同语义。
- 无活动 change 时，业务段各检查统一输出 SKIP，消除「接线检查在空闲态假 PASS」。
- 量具自证增加空组 / PASS+SKIP / 业务 FAIL / 全空 / JSON 对齐五类断言。
- 规则层四份文档同步 + 运行时副本 revision 同步。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A | 分组三态 + 退出码 2 | 语义最诚实；CI 可区分未评估 | 既有 CI 期望 0 的地方需改判 | 高 | 采纳 | 不适用 |
| B | 只加 WARN 行，退出码不变 | 改动最小 | 「未评估」仍被当放行；与 brief 目标冲突 | 高 | 否决：未解决假 pass | CI 不能消费退出码时 |
| C | 空组直接判 FAIL | 强制有对象 | 干净克隆永远红；把「无对象」与「坏对象」混同 | 中 | 否决：误伤模板克隆 | 不适用 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 校验器 Report 汇总出口 + 7 个业务检查的空闲态分支 |
| 上游 / 下游 | 人类输出与 JSON 均新增三态；CI 需把 2 视为未放行 |
| 数据 / 契约 | 无持久化；只新增 JSON 字段，不改既有键 |
| 运维 / 部署 | 干净克隆自检退出码由 0 变 2（预期行为） |
| 风险 | 既有脚本若把「退出 0」当唯一绿灯，会漏掉未评估态 |

## 5. Source Items

### 源材料条目清单

- `X1`：分组级三态定义（pass / fail / not_evaluated）
- `X2`：空组或全 SKIP ⇒ NOT EVALUATED，不得计入通过
- `X3`：退出码 0/1/2，FAIL 优先于未评估；CI 不得把 2 当 pass
- `X4`：JSON 增加 overall 与 segments（含计数与检查清单）
- `X5`：量具自证覆盖空组 / 全 SKIP / FAIL / 全空 / JSON 对齐
- `X6`：规则层（规则文档 / 执行文档 / 词汇表 / 引导文档）同步新语义
- `X7`：运行时副本同步，派生 revision 更新
- `X8`：不改 per-check 判定、不加 CLI 子命令（保持 42/42）、不引入 WARN
- `X9`：本轮不改 CI 工作流文件

### 全量映射表

| 源条目 | REQ ID | 内容 | 三态 | 落点/依据 |
|--------|--------|------|------|-----------|
| X1 | REQ-TRI | 分组三态判定 | 本次纳入 | 本 change 交付 |
| X2 | REQ-NEV | 空组/全 SKIP 的未评估语义 | 本次纳入 | 本 change 交付 |
| X3 | REQ-EXIT | 退出码 0/1/2 与 FAIL 优先 | 本次纳入 | 本 change 交付 |
| X4 | REQ-JSON | overall + segments | 本次纳入 | 本 change 交付 |
| X5 | REQ-SELF | 量具自证新增用例 | 本次纳入 | 本 change 交付 |
| X6 | REQ-DOC | 四份规则层文档同步 | 本次纳入 | 本 change 交付 |
| X7 | REQ-COPY | 运行时副本 revision 同步 | 本次纳入 | 本 change 交付 |
| X8 | REQ-GUARD | 既有判定与命令表不变 | 本次纳入 | 本 change 交付 |
| X9 | — | CI 工作流文件改造 | 显式范围外 | Non-Goal；第 1 次 |

### 原理上限

- **输入不可枚举**：源材料为用户修复指令与仓库现状；若后续改为自由文本需求，本闭包判据前提不成立；触发条件 = 需求源改为不可编号材料时。
- **源材料自身不完整**：本判据只保证「不丢已发现的源条目」，完备性上限 = 源材料完备性上限；触发条件 = 指令提供方变更时。

## 6. Explicit Non-Goals

- 不改 per-check 的 PASS/FAIL/SKIP 判定与 ADVISORY_CHECKS 的 strict 语义。**唯一例外**：无活动 change 时业务检查由「空转 PASS」收敛为 SKIP（这是本 change 的核心修复，见 REQ-NEV；撤销该例外会重新引入假 pass）。
- 不新增校验器子命令（命令表保持 42/42）。
- 不引入 WARN 等第四种 per-check 状态。
- 不改 G0–G5 分级与既有门禁表。
- 本轮不改 CI 工作流文件（X9）。

## 7. 需求对抗清单（Phase 0 出口 · 随提案携带）

| ID | 对抗问题 | 处置 |
|----|----------|------|
| C1 | 空组判 pass 是否只是「计数为空」而非「业务通过」 | 新增 REQ-NEV，要求 not_evaluated 且退出 2 |
| C2 | PASS + SKIP 是否会被误判未评估 | 明确「至少 1 个非 SKIP」即 pass；selftest 覆盖 |
| C3 | FAIL 与未评估同时存在时谁优先 | REQ-EXIT 规定 FAIL 优先，退出 1 |
| C4 | JSON 与文本返回码是否会分叉 | REQ-JSON 要求同语义；selftest 对齐 |
| C5 | 为让干净态变 2 是否偷偷改既有判定 | REQ-GUARD 禁止改判定；只把空闲态检查收敛为 SKIP |
