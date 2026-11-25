# Requirement Trace: <change-name>

**Change**: `<change-name>`
**用途**: 意图 → REQ → 设计/ADR/选型 → 任务 → AS/测试 → 证据 追溯。G2 核对意图映射与 REQ→设计/任务/AS；G3 核对 REQ→测试/证据（落点见下方）。

> **落点纪律（防 G2 drift）**：
> - G2 被审：`openspec/changes/{name}/requirement-trace.md`
> - G3 被审：`openspec/changes/{name}/evidence/requirement-trace.md`（Phase 3 更新测试/证据时只改 evidence 副本）
> 两份文件不得共用同一路径跨 G2/G3。

## 0. 意图 → 需求映射

> **G2 核对**：每个 `INT-*` 至少映射一个 REQ；每个 REQ 至少回溯一个 `INT-*`，或写 `N/A: <理由>`。
> 映射来源 = `clarify.md §0″ 意图理解卡`；不得只凭聊天上下文记忆。
> 机械核 = `python3 scripts/verify.py trace`（advisory；`--strict` 升 FAIL）。

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|--------|---------------------|--------|------|-------------|
| INT-1 | `<业务结果>` | REQ-1 | mapped | `clarify.md §0″` |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 | `design.md` §x / ADR-xxxx / `selection-matrix.md` §y | T01 | AS-R1-1 / T-R1-01 | `evidence/…` 或 —（G2 可暂空） | mapped |

> 状态 ∈ {open, mapped, verified, deferred, N/A}。N/A 须在证据列写理由。
