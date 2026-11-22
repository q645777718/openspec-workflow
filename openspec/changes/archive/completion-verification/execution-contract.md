# Execution Contract: completion-verification

**Change**: `completion-verification`  **Status**: designed

> 串行语义：按 blocking edges 顺序逐张推进；`执行者` 一律为 `—`（主 Agent 执行）。

| ID | Title | What it delivers | Blocked by | Status | attempt | Acceptance criteria |
|----|-------|------------------|-----------|--------|---------|---------------------|
| T01 | 完成判定 capability | 新规约（R1–R4 + 矩阵 + 样本）；词汇表 4 术语 | — | ready-for-agent | 0 | `V11-R1-1`…`V11-R4-1`、`V11-X-1` 全通过；R↔V 差集为空；无路径与代码片段 |
| T02 | 规则层/执行层接线 | `AGENTS.md`（五门 + 写权）；`WORKFLOW.md`（记录行字段 + 各 fatal 门禁 exit + Phase 2 清单 + Phase 4 `limitations`） | T01 | ready-for-agent | 0 | `V11-R1-1`、`V11-R2-1`、`V11-R4-1` 通过 |
| T03 | 台账模板 | 门禁记录表加 `verified` 列 + 说明 | T02 | ready-for-agent | 0 | 表头含 `verified`；取值域 `{true,false}`；写权注明 |
| T04 | 校验器 | `check_workpad` 校验 `verified` + 2 坏样本 | T03 | ready-for-agent | 0 | `V11-R2-2` 通过；2 条坏样本均被抓住；`all` 与 `selftest` 全绿 |
| T05 | 集成验收 | 自举核对 / 反例演练 / 基准哈希 | T04 | ready-for-agent | 0 | 反例演练 2 项按预期；R↔V 自查为空 |

## implementation notes
- **per-ticket 超时预算**：默认 30 min；T04（校验器 + 坏样本）为宽粒度，声明 **60 min**。
- **落点纪律**：`verified` 的**写权**只在规则文档写一处；五门定义只在 `completion-verification` 规约写一处；操作步骤只在执行文档。
- **复用而非新增**：R3 的 drift 复用既有 drift 五步；`verified` 不改 `baseline-hash` 算法。
- **同步动作**（T05 之后）：zcode 与 cursor 的运行时副本同步（需授权）由主 Agent 执行。
