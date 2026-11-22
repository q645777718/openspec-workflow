# workpad — matt-onramp-hardening

`target`: openspec-workflow @ gitee October123123/openspec-workflow  
`change`: matt-onramp-hardening  
`mode`: 用户覆盖完整六阶段（显式要求直接修改归档并 push）

## 门禁记录

| gate | conclusion | verified | mode | attempt | baseline-hash | notes |
|------|------------|----------|------|---------|---------------|-------|
| G0-G4 | user-override skip formal QC/review | n/a | 推倒重来不适用 | 1 | n/a | 用户要求直接改规则层并归档推送 |
| G5 | archive dir present | true (main Agent) | — | 1 | see git tree | 本归档目录 |

## 进度

- [x] 落地 WORKFLOW/AGENTS/config/skills/UPSTREAM/spec/invariants
- [x] 写归档产物
- [ ] push origin master
- [ ] sync ~/.cursor 运行时副本

## 已知风险

- 用户覆盖跳过 Phase 2/4 正式裁判；依赖后续使用中暴露问题再开微调 change
- skills.sha256 全量重算，与旧 baseline 不可比
- Cursor/ZCode 运行时副本若不同步，本地 /sdd 仍见旧独立流程

## 下一步命令

```bash
git push origin master
# 然后 rsync 规则集到 ~/.cursor/openspec-workflow 与增量 skills
```
