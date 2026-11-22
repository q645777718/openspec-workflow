mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@90cacb7e24be
target=/Users/mjl/.zcode/workspace/default/openspec-workflow@nogit
change=codegraph-architect-impact

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |
|---------|-----------|---------------|------|------|---------|--------|----------|
| G0 | CONTEXT.md + docs/adr/*.md | f7387a316bfc | pass | — | 1 | 2026-11-05T11:23:02+08:00 | true |
| G2 | design + contract + AS + specs（含 doc-config-governance delta） | 98525914bf92 | pass | — | 1 | 2026-11-05T11:40:00+08:00 | true |
| G3 | 落地文件集+证据指纹（规避 workpad 自指） | 069c1f530e8e | pass | — | 1 | 2026-11-05T11:40:00+08:00 | true |
| G4 | 实现产物集 + 规约集（审查报告） | — | pass | — | 1 | 2026-11-05T11:40:00+08:00 | true |
| G5 | 归档目录 + 同步结果 | — | pass | — | 1 | 2026-11-05T11:40:00+08:00 | true |

### 申报（删除 / 改名）

## 进度

### Phase 0 — Align
- 状态: done（共同理解确认；见历史决策 Q1–Q9）

### Phase 1 — Design
- 状态: done
- 产物: proposal/design/specs/AS/contract/scenarios

### Phase 2 — QC
- 状态: done；qc-report pass（isolation=degraded；种红计划后补齐）

### Phase 3 — Apply
- W0: done — evidence/w0-toolchain.md；ensure --check PASS；init/explore OK
- T01–T05: done — AGENTS/WORKFLOW/templates/architect/codegraph-impact/config/invariants/CURSOR/context-manifest/glossary
- 可证伪: CG-R3-1 / CG-R6-1 完成
- 副本: `~/.zcode/skills/openspec-sdd/SKILL.md` + `~/.cursor/skills/sdd/SKILL.md` revision=`90cacb7e24be`
- 共享规约: `openspec/specs/doc-config-governance` 技能口径已更新

### Phase 4 — Review
- review-report.md: pass

### Phase 5 — Archive
- 待移动至 archive/

### Confusions

- ensure 首次 npm 全局装后 PATH 仍指向旧 ~/.local/bin；已用 `codegraph upgrade 1.6.2` 对齐 pin（记入 ensure 使用说明可后续加强）

## 已知风险

- （已消解）运行时副本曾落后；现已同步至 `90cacb7e24be`

## resume
- phase: 5
- waiting-for: —
- next-cmd: archive
