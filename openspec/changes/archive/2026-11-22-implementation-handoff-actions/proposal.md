# Proposal: implementation-handoff-actions

## 源材料闭包（左集合）

| ID | 源条目 | 处置 | 落点 |
|----|--------|------|------|
| D1 | 契约实现票增三块 | 本 change | templates/execution-contract.md |
| D2 | design §4 下游实现票列 | 本 change | templates/design.md |
| D3 | implement-trace advisory | 本 change | scripts/verify.py |
| D4 | WORKFLOW/AGENTS/glossary | 本 change | 规则集 |
| D5 | selftest 三坏样本 | 本 change | scripts/verify.py |
| D6 | Non-Goals：不改 implement；CodeGraph 可 N/A；不替 Phase4 | 显式范围外 | Non-Goals |

## Non-Goals

- 不改 `.opencode/skills/implement/SKILL.md`
- 不要求每次 CodeGraph（N/A 可）
- 不替代 Phase 4 审查结论

## 成功标准

- 本 change 契约票带三块；implement-trace 绿；commands 40/40；selftest 三坏样本抓住
