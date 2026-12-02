# Requirement Trace: cursor-sdd-e2e-dogfood

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|---|---|---|---|---|
| INT-1 | Cursor 上 SDD e2e 狗粮，证明流水线可用 | REQ-1, REQ-2, REQ-3, REQ-4, REQ-5 | mapped | clarify.md §0″；Q1–Q5 均为用户明确选择 |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|---|---|---|---|---|---|
| REQ-1 | design 主路径 | T-replay / T-archive | AS-E2E-1 / AS-E2E-2 | workpad + archive | mapped |
| REQ-2 | proposal Non-Goals | T-design | V2-R2-1 | Out of Scope | mapped |
| REQ-3 | Q2 / 失败模式 | T-replay | V2-R2-2 | Confusions | mapped |
| REQ-4 | D-tech 复用 | T-replay | AS-REUSE-1 | evidence/ | mapped |
| REQ-5 | Seam-H1 | T-h1 | AS-H1-1..3 / AS-HOST-1 | `.decisions/` | mapped |
