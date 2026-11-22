# Requirement Trace: architecture-fitness-gates

**Change**: `architecture-fitness-gates`  
**用途**: REQ → 设计/任务/AS/测试/证据 追溯。G2 核对 REQ→设计/任务/AS；G3 核对 REQ→测试/证据（见 `evidence/requirement-trace.md`）。

> **落点纪律（防 G2 drift）**：
> - G2 被审：本文件
> - G3 被审：`evidence/requirement-trace.md`
> 两份文件不得共用同一路径跨 G2/G3。

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-FIT | `design.md` §2 QAS-1 / §3′ BL1；`architecture-fitness.md` §2 | T00, T01, T03 | AF-R1-1 / G-AF-R1-1 / B-AF-R1-1 | —（G2 可暂空；G3 见 evidence 副本） | mapped |
| REQ-SEAM | `design.md` §4 / §6；`architecture-fitness.md` §3 | T01, T03 | AF-R2-1 / G-AF-R2-1 / B-AF-R2-1 | — | mapped |
| REQ-ADR | `design.md` §5；`architecture-fitness.md` §4；ADR-0005/0006 | T01, T03 | AF-R3-1 / G-AF-R3-1 / B-AF-R3-1 | — | mapped |
| REQ-WIRE | `design.md` §2 QAS-4/5 / §7 / §12 | T01, T02, T03 | AF-R4-1 / G-AF-R4-1 / B-AF-R4-1 | — | mapped |
| REQ-TPL | `design.md` §4 S-Review；proposal §2 | T00, T04 | AF-R5-1 / G-AF-R5-1 / B-AF-R5-1 | — | mapped |
