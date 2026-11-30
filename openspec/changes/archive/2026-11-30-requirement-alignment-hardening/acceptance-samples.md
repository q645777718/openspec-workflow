# Acceptance Samples

| AS-ID | 场景 | 预期 |
|---|---|---|
| AS-RA-1 | 入口未确认 | 不得进 Phase 1 |
| AS-RA-6 | 中断恢复 | 已答不复问 |
| AS-RA-9 | ZCode 交互 | 真实 response |
| AS-RA-11 | 缺 G0 | 拒绝 |
| AS-RA-14 | 伪造确认 | 拒绝 |

## positive samples
- AS-RA-1 正常入口 + 已确认基线 → Phase 1 放行。

## negative samples
- AS-RA-14 伪造确认/篡改基线 → 拒绝。
