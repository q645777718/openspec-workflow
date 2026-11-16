# Sync Report: implementation-depth-adjudication

## 共享规约

- 已同步 / 确认：`openspec/specs/implementation-depth/spec.md`
- 已增量：`openspec/specs/gate-quality/spec.md`（R10 构成深度接线）

## 运行时副本

- 复算 revision = `0f24c408cbca`
- 已更新派生标记：`~/.zcode/skills/openspec-sdd/SKILL.md` 及挂载的 `/sdd` 副本
- 已执行：`./scripts/install-agent-runtime.sh`
- 已 rsync 规则集关键面至 `~/.cursor/openspec-workflow/`（及 install 脚本的 ZCode 工作流目录）

## 校验

```text
python3 scripts/verify.py revision  → PASS（派生标记 = 0f24c408cbca）
python3 scripts/verify.py pinned-skills →（随 install 后自检）
```
