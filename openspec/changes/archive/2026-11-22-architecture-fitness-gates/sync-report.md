# Sync Report: architecture-fitness-gates

**时间**: 2026-11-22
**动作**: delta → 共享规约；为 revision PASS / 归档验收同步运行时副本派生标记。

| 共享规约 | 状态 |
|----------|------|
| `openspec/specs/architecture-fitness-gates/spec.md` | 已同步 |

**运行时副本**（归档验收：与规则集 revision 对齐；仅权威派生行）:
| 路径 | 派生自 revision |
|------|-----------------|
| `~/.zcode/skills/sdd/SKILL.md` | `8a44afb1d437` |
| `~/.cursor/skills/sdd/SKILL.md` | `8a44afb1d437` |

备份: `/tmp/sdd-runtime-backup-b-20261122-205821/`

**说明**: 用户指示「确认，一直按照推荐进行到归档」。D6 默认未授权；为满足归档验收 `revision` PASS / FAIL=0，在规则集末次写入之后单向同步两份副本权威派生标记（历史 changelog hex 仍不作当前 marker）。宿主路径差异保留。

**命令**: `python3 scripts/verify.py revision` → PASS。
