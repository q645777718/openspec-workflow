# Archive Report: implementation-depth-adjudication

**归档日期**: 2026-11-16  
**revision**: `0f24c408cbca`  
**裁决**: 完成并归档

## 交付摘要

为 openspec-workflow 补上**构成深度裁决**：活动 change 须有 `constituent-depth.md`（或合法整表 N/A）；`deep` 映射 VM/DoD；`shallow` 须 `upgrade:`；G2/G3 经 `verify.py constituent-depth` 形状核对；与 `DEEPENING` 正交。

## 关键落点

| 类别 | 路径 |
|------|------|
| 新规约 | `openspec/specs/implementation-depth/spec.md` |
| 门禁增量 | `openspec/specs/gate-quality/spec.md`（R10） |
| 模板 | `templates/constituent-depth.md`；`templates/design.md` 摘要节 |
| 配置 | `openspec/config.yaml`（产物 + G2 paths） |
| 校验器 | `scripts/verify.py` → `constituent-depth` |
| 规则/执行 | `AGENTS.md` / `WORKFLOW.md` |
| 词汇 | `docs/glossary.md` / `CONTEXT.md` |
| 专家边界 | 架构师 + 验收对抗者（`.opencode/agents` 与 `agents/`） |

## 校验摘录

```text
python3 scripts/verify.py constituent-depth  → PASS
python3 scripts/verify.py revision           → PASS（0f24c408cbca）
python3 scripts/verify.py commands           → PASS
```

## 运行时副本

见 `sync-report.md`：派生标记已对齐；`install-agent-runtime.sh` 已执行。

## 遗留 / 已知上限

- V1 不做全仓语义/AST 空心扫（Phase 0 Non-Goals）。
- G3 配置 `paths` 仅含 workpad 时存在自指哈希鸡生蛋；归档后活动台账不再纳入 `verify workpad`。后续若要活动期可复算，须另 change 规范「台账自指规范化」或把 G3 paths 改为落地文件集并集。
