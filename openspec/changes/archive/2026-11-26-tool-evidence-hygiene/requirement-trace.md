# Requirement Trace: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**用途**: 意图 → REQ → 设计/ADR/选型 → 任务 → AS/测试 → 证据 追溯。G2 核对意图映射与 REQ→设计/任务/AS；G3 核对 REQ→测试/证据（落点见下方）。

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|--------|---------------------|--------|------|-------------|
| INT-1 | 已用只读工具得到结论后不再开多余 Shell；Aborted 前止损 | REQ-1 | mapped | `clarify.md §0″` / `§1′` |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 | `design.md` §3 候选 B / §4 Seam S1–S2 | T01–T04 | AS-TEH-1..6 | `evidence/test-results.md` | verified |
