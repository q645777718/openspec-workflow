# Assumptions: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**Owner**: `engineering-technical-writer`

> 假设台账。状态域：open | validated | invalidated | expired

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | core 规则包每阶段注入足以让 Agent 读到本约束 | `openspec/ext/rule-packs.json` core `anchors` 已含 AGENTS/WORKFLOW/glossary 三锚点 | 规则存在但运行时不生效 | `python3 scripts/rules_pack.py verify` | engineering-technical-writer | validated | 2026-11-26 |
| A2 | 运行时副本位于用户作用域，同步需用户显式授权 | `scripts/install-agent-runtime.sh` 写入 `~/.cursor`、`~/.zcode`、`~/.agents` | 副本未同步则本变更在运行时不生效 | `python3 scripts/verify.py copies` / `revision` | engineering-technical-writer | validated | 2026-11-26 |
