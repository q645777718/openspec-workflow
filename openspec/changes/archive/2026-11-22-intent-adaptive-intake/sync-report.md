# Sync Report: intent-adaptive-intake

**时间**: 2026-11-22
**动作**: delta → 共享规约；运行时副本已按用户授权同步派生标记。

| 共享规约 | 状态 |
|----------|------|
| `openspec/specs/intent-adaptive-intake/spec.md` | 已存在/保持 synced |

**运行时副本**（本次授权，仅此二文件）:
| 路径 | 派生自 revision |
|------|-----------------|
| `~/.zcode/skills/sdd/SKILL.md` | `54d77f713788` |
| `~/.cursor/skills/sdd/SKILL.md` | `54d77f713788` |

备份目录: `/tmp/sdd-runtime-backup-20261122-202027/`

**当前 marker**：两份副本第 40 行权威派生标记均为 `派生自 \`revision\` = \`54d77f713788\``。  
**历史 changelog**：正文第 1/3/5/7/17 行仍保留旧增量 hex（zcode 侧含 `f28600a380f9` 等；cursor 侧含 `d5527198d16d` 等）——**仅作历史记录，不作为当前 marker**；`verify.py revision` 只核权威派生行。

**宿主差异**：路径前缀 `~/.zcode` ↔ `~/.cursor` 有意保留；`copies` 因配置清单只登记 zcode 一份 ⇒ SKIP（合法）。

**命令**: `python3 scripts/verify.py revision` → PASS（exit=0）。
