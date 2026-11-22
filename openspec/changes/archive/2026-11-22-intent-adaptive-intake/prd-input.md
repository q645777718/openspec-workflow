# PRD 输入（需求源模式 B：本轮会话归档）

## 来源

- 用户任务：在 openspec-workflow 规则集上串行落地 **三 change 计划**（WIP=1），本文件只锚定 **Change A = `intent-adaptive-intake`**。
- 约束（用户定稿）：仅 Python 标准库；新语义门禁先 advisory（`ADVISORY_CHECKS` / `--strict`）；运行时副本未授权不改。

## 三 change 计划（Focus = Change A）

| 代号 | Change 名 | 本轮关系 |
|------|-----------|----------|
| **A** | `intent-adaptive-intake` | **本次交付**：自适应 clarify 需求画像 + REQ 编号追溯 + `verify.py intake/trace` + A-T00 脚手架 |
| B | （后续） | A 停确认后再开；不得并行 |
| C | （后续） | B 之后；不得并行 |

## Change A 定稿意图（三项 + 脚手架）

1. **自适应需求画像（intake）**  
   Phase 0 `clarify.md` 增加「需求画像」字段（类型 / 变更面 / 风险 / 未知度等），覆盖网格增加「适用性」列；类型·变更面驱动必答维度。  
   **合并标准**：`verify.py intake` 可核对画像枚举、REQ 条目与必答维度处置；默认 advisory，`--strict` 升 FAIL。

2. **REQ 追溯（trace）**  
   G2 用 change 根 `requirement-trace.md`；G3 用 `evidence/requirement-trace.md`（分文件防 drift）。  
   **合并标准**：`verify.py trace` 核对 REQ 全覆盖、G2 设计/任务/AS、G3 测试/证据、无孤儿 AS。

3. **接线与样例**  
   命令表 / AGENTS advisory 门禁 / config G2·G3 产物 / order-export 样例 / selftest（含 A-T00 模板字段与 soft/strict intake）。  
   **合并标准**：`selftest` 绿；`intake`/`trace` 列入 `ALL_CHECKS` 与 BUSINESS_SEGMENT。

4. **A-T00 脚手架**  
   报告模板「返工模式」可被 `_field` 解析；seed 进度计数纪律。

## 非目标（整包摘要）

- 不把 intake/trace 默认升为 fatal gate-id（保持 advisory）。
- 不引入第三方依赖；不 vendor 新引擎。
- 未获用户授权时不同步运行时副本（降级 advisory + 死文档风险登记）。
