# Execution Contract: tdd-readability-hardening

**Change**: `tdd-readability-hardening`  
**Owner**: `engineering-backend-architect`  
**Status**: active  
**WIP**: 1（串行）

## Tickets

| ID | 标题 | 角色 | 落地文件集（去重） | blocking | Pass-state |
|----|------|------|-------------------|----------|------------|
| T01 | 规则层 RGR 覆盖 + glossary + Phase3 规程/检查项 | engineering-backend-architect | AGENTS.md, WORKFLOW.md, docs/glossary.md, CONTEXT.md | — | 检索覆盖句；Phase3 含 refactor-log |
| T02 | 新建 companion `tdd-readability` | engineering-backend-architect | .opencode/skills/tdd-readability/** | T01 | 技能文件存在；含 RGR/软预算/正反例 |
| T03 | `verify.py refactor-log` + 命令表行 | engineering-backend-architect | scripts/verify.py, WORKFLOW.md | T01 | `python3 scripts/verify.py refactor-log` 可跑 |
| T04 | allowlist 33 + 清单口径 + record-skills | engineering-backend-architect | scripts/invariants.json, AGENTS.md, README.md, scripts/baselines/skills.sha256 | T02 | `skill-count` PASS；`skills` PASS |
| T05 | 运行时副本同步（授权时） | engineering-backend-architect | 用户作用域副本 | T01 | revision 对齐或 advisory 死文档声明 |
| T06 | QC/Review/归档/同步规约 | engineering-technical-writer | openspec/changes/archive/…, openspec/specs/** | T04 | G2–G5 台账行 |

## 闭环

规则集 change → 业务闭环 **N/A**（理由：无跨 seam 运行时主路径；以 refactor-log 种红为证明）。

## AS refs

实现验收映射：`acceptance-samples.md` 中 G/B-TLR-*、G/B-V4-R2-1。
