Mac:/Users/amireux/Documents/project/openspec-workflow@nogit
target=/Users/amireux/Documents/project/openspec-workflow@nogit
change=trusted-evidence-and-reuse-precision

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |
|---------|-----------|---------------|------|------|---------|--------|----------|
| G0 | clarify/assumptions/open-questions/CONTEXT/ADR | ee6329b0f312 | pass | — | 1 | 2026-11-30T21:20+0800 | true |
| G2 | specs + design + samples + contract + 深度/选型/架构/测试策略/追溯/适应度 | 58491f19f424 | pass | — | 2 | 2026-11-30T21:55+0800 | true |
| G3 | specs + contract + evidence/** | 68acdc6cb992 | pass | — | 2 | 2026-11-30T22:00+0800 | true |
| G4 | 实现产物集 + 规约集；N/A: 语义审查（实现产物集由契约声明，无静态文件集；以独立审查报告为证据） | e2a799878d07 | return | 微调回流 | 1 | 2026-11-30T22:10+0800 | false |
| G4 | 实现产物集 + 规约集；N/A: 语义审查（实现产物集由契约声明，无静态文件集；以独立审查报告为证据） | bff5f42c2d2c | return | 微调回流 | 2 | 2026-11-30T22:50+0800 | false |
| G4 | 实现产物集 + 规约集；N/A: 语义审查（实现产物集由契约声明，无静态文件集；以独立审查报告为证据） | bff5f42c2d2c | pass | — | 3 | 2026-12-01T00:20+0800 | true |

## 进度

| change | phase | agent | ticket | attempt |
|--------|-------|-------|--------|---------|
| trusted-evidence-and-reuse-precision | 3 | engineering-backend-architect | T01 | 1 |
| trusted-evidence-and-reuse-precision | 3 | engineering-backend-architect | T02 | 1 |
| trusted-evidence-and-reuse-precision | 3 | engineering-frontend-developer | T03 | 1 |
| trusted-evidence-and-reuse-precision | 3 | engineering-backend-architect | T04 | 1 |
| trusted-evidence-and-reuse-precision | 4 | engineering-code-reviewer | T04-remediation | 2 |

### 申报（删除 / 改名）

### Confusions

- G2 attempt 1 = 首轮 QC `pass`；其后仅做 advisory 级修正（requirement-trace 的 AS 范围写法展开、证据计数校正），未改需求/设计语义；G2 基准按修正后产物集复算并以 attempt 2 记录。
- G4 attempt 1 = 首轮审查 `return-to-phase-3`（微调回流），阻断项为签名类型守卫与只读目标 fail-closed；修复与新增测试见 `evidence/review-remediation.md`，attempt 2 复核 `pass`。
- G4 被审产物集含契约声明的实现产物集，配置清单未声明静态文件集（`unrecomputable`）；上表 hash 为本次实际审查的稳定产物集（spec/contract/design + 5 个源码 + 2 个测试）的聚合，供追溯，不作为配置门禁的静态复算值。
- requirement-ledger：本 change 为 opt-in，但无真实人类 `requirement_scope` 批准；验收期间用 harness 生成的批准已删除，不写入 PASS。详见 `evidence/requirement-ledger-status.md`；`flow_gate.phase` 会在该门禁处停下等待真实用户决策。
