# Proposal: intent-adaptive-intake

## 1. 范围与源材料

### 1.0 源材料条目清单

- `S1`：clarify 需求画像 + 覆盖网格适用性 + 类型/变更面驱动必答维度（REQ-PROFILE）
- `S2`：REQ→设计/任务/AS/测试/证据追溯，G2/G3 分文件（REQ-TRACE）
- `S3`：verify 子命令 intake/trace 接入命令表、ALL_CHECKS、AGENTS advisory、config（REQ-WIRE）
- `S4`：A-T00 报告模板字段可解析 + seed 进度计数（REQ-AT00）
- `S5`：docs/examples（含 order-export）与 selftest 夹具对齐（REQ-EXAMPLE）

### 1.1 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|--------|------|------|-----------|
| S1 | REQ-PROFILE：自适应需求画像与适用性网格 | 本次纳入 | 本 change 交付 |
| S2 | REQ-TRACE：REQ 追溯双落点 + trace 检查 | 本次纳入 | 本 change 交付 |
| S3 | REQ-WIRE：intake/trace 接线与规则层声明 | 本次纳入 | 本 change 交付 |
| S4 | REQ-AT00：A-T00 脚手架 | 本次纳入 | 本 change 交付 |
| S5 | REQ-EXAMPLE：样例与 selftest | 本次纳入 | 本 change 交付 |

> **原理上限登记**：
> 1. **输入不可枚举**（触发条件 = 未来用户以散文追加「画像字段」而未编号时，须先编号化再闭包）；
> 2. **源材料自身不完整**（触发条件 = 三 change 计划中 B/C 细节未展开时，本提案只保证 Change A 左集合不丢；B/C 另开 change）。

## 2. 背景与问题

流水线精于校验「已声明的东西是否合规」，对 Phase 0「该问什么 / REQ 是否可追溯」偏盲：clarify 缺少类型驱动深度，REQ 无机器可读追溯链，校验器无 `intake`/`trace` 入口 ⇒ 假共识与孤儿样本难以及早暴露。

## 3. 方案

- 扩展 `templates/clarify.md`：§0 需求画像、网格「适用性」、DoR「需求画像已定 / REQ 条目已编号」、问题卡 13 列。
- 新增 `templates/requirement-trace.md`；acceptance-samples 增「REQ ↔ AS 映射」。
- `scripts/verify.py`：`check_intake` / `check_trace`；`ADVISORY_CHECKS`；CLI `--strict`；接入 `ALL_CHECKS` / BUSINESS_SEGMENT / selftest（含 A-T00 与 soft/strict）。
- 规则层：`WORKFLOW.md` 命令表与 Phase 检查项；`AGENTS.md` advisory 覆盖；`openspec/config.yaml` G2/G3 含 requirement-trace。
- 样例：`docs/examples/order-export/` 对齐新形状。

## 4. Non-Goals

- 不将 `intake`/`trace` 升为独立 fatal gate-id（保持 advisory + `--strict`）。
- 不实现 Change B/C 内容。
- 不新增第三方依赖。
- 未授权时不同步运行时副本（降级路径见 DoD）；**本轮已获一次性授权并完成同步**。
- 不改动既有 G0–G5 fatal 分级表的 gate-id 集合（仅 advisory 增列）。

## 5. 风险

| 风险 | 缓解 |
|------|------|
| 旧 change 缺画像被误伤 | 默认 advisory；仅 `--strict` 升 FAIL |
| G2/G3 共用同一 trace 文件导致 drift | 分文件纪律 + config 注释 |
| 运行时副本未同步 | **已关闭**：授权同步至 `54d77f713788`；`revision` PASS；历史 changelog hex 不作当前 marker |
