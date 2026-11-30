# 运行时副本同步（用户已授权）

**授权**：用户 2026-11-30 明确授权同步 `~/.zcode/skills/openspec-sdd/SKILL.md` 与
`~/.cursor/skills/sdd/SKILL.md`。
**规则集 revision**：`23e939aa332a`（AGENTS.md + WORKFLOW.md + docs/glossary.md 复算）

## 执行

```bash
# 更新规则集内派生副本标记
runtime-skills/sdd/SKILL.md                  bac0f33631d5 → 23e939aa332a（2 处）
runtime-skills/workflow-conductor/SKILL.md   bac0f33631d5 → 23e939aa332a（2 处）
# 同步到用户作用域（逐字节一致）
cp runtime-skills/sdd/SKILL.md ~/.zcode/skills/openspec-sdd/SKILL.md
cp runtime-skills/sdd/SKILL.md ~/.cursor/skills/sdd/SKILL.md
```

## 验证

```text
python3 scripts/verify.py revision
PASS=1 FAIL=0
  /Users/mjl/.zcode/skills/openspec-sdd/SKILL.md → 23e939aa332a
  /Users/mjl/.cursor/skills/sdd/SKILL.md → 23e939aa332a

python3 scripts/verify.py copies
PASS=1 FAIL=0
  sha256 feac1ba67fdfae95…（两份一致）
```

结论：运行时副本已同步，不再处于“死文档状态”。
