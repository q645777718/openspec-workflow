# Requirement Trace: acceptance-coverage-closure

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|--------|---------------------|--------|------|-------------|
| INT-1 | 完成前按已确认标准逐项核证据并只派缺项 | REQ-1 | mapped | clarify.md §0″ |
| INT-1 | 完成前按已确认标准逐项核证据并只派缺项 | REQ-2 | mapped | clarify.md §0″ |
| INT-1 | 完成前按已确认标准逐项核证据并只派缺项 | REQ-3 | mapped | clarify.md §0″ |
| INT-1 | 完成前按已确认标准逐项核证据并只派缺项 | REQ-4 | mapped | clarify.md §0″ |
| INT-1 | 完成前按已确认标准逐项核证据并只派缺项 | REQ-5 | mapped | clarify.md §0″ |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 | design D1 / 分母规则 | T01 | V-R1-1 / S1 | evidence/acceptance-report.json | verified |
| REQ-2 | design QAS-2 | T01/T02 | V-R2-* / S2–S4 | evidence/acceptance-report.json | verified |
| REQ-3 | design 入口 | T02 | V-R3-1 / S7 | evidence/acceptance-report.json | verified |
| REQ-4 | design QAS-3 | T01 | V-R4-* / S5–S6 | evidence/acceptance-report.json | verified |
| REQ-5 | design 可复跑 | T04 | V-R5-1 | scripts/acceptance_closure_accept.py | verified |
