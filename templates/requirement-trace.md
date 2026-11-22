# Requirement Trace: <change-name>

**Change**: `<change-name>`
**用途**: REQ → 设计/任务/AS/测试/证据 追溯。G2 核对 REQ→设计/任务/AS；G3 核对 REQ→测试/证据（落点见下方）。

> **落点纪律（防 G2 drift）**：
> - G2 被审：`openspec/changes/{name}/requirement-trace.md`
> - G3 被审：`openspec/changes/{name}/evidence/requirement-trace.md`（Phase 3 更新测试/证据时只改 evidence 副本）
> 两份文件不得共用同一路径跨 G2/G3。

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 | `design.md` §x / ADR-xxxx | T01 | AS-R1-1 / T-R1-01 | `evidence/…` 或 —（G2 可暂空） | mapped |

> 状态 ∈ {open, mapped, verified, deferred, N/A}。N/A 须在证据列写理由。
