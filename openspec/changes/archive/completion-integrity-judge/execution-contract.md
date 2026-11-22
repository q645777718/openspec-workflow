# Execution Contract: completion-integrity-judge
| ID | Title | What it delivers | Blocked by | Status | attempt | Acceptance criteria |
|----|-------|------------------|-----------|--------|---------|---------------------|
| T01 | 规约 delta + 术语 | `completion-verification` delta（R5/AC7/行/样本/DoD）；词汇表 1 术语 | — | ready-for-agent | 0 | `V11-R5-1` 通过；R↔V 差集为空；无路径与代码片段 |
| T02 | 台账模板 | 新增 `### 申报（删除 / 改名）` 段 | T01 | ready-for-agent | 0 | 段存在；允许为空 |
| T03 | 执行层/规则层 | `WORKFLOW.md` 命令表 + 台账纪律；`AGENTS.md` 完成判定小节 | T02 | ready-for-agent | 0 | 命令表含 `completion`；申报纪律可检索 |
| T04 | 校验器 | `completion` 子命令 + 夹具补项 + 2 坏样本 | T03 | ready-for-agent | 0 | `all` 与 `selftest` 全绿；2 坏样本被抓住 |

## implementation notes
- per-ticket 超时：默认 30 min；T04 = **60 min**。
- 复用而非新增：不新增产物类；不新增门禁；`completion` 复用 `change_dirs` / 台账解析。
- 可达性义务：`completion` 必须列入执行文档命令表（否则 `commands` 子命令会 FAIL）。
