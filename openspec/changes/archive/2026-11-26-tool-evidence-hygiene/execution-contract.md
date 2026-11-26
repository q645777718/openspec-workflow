# Execution Contract: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**Status**: implementing
**输入**: proposal/design（规则层文档 change；无产品业务代码）
**风险档**: light（只改规则文档 / core 包锚点 / 派生 skill 短链）

## 落地文件集

- `AGENTS.md`（决策节「工具取证卫生（硬约束）」）
- `WORKFLOW.md`（操作节「工具取证卫生（Shell / 脚本触发前）」）
- `docs/glossary.md`（术语「工具取证卫生」）
- `openspec/ext/rule-packs.json`（core 锚点）
- `docs/ext/rule-packs.md`（core 描述）
- `runtime-skills/sdd/SKILL.md` / `runtime-skills/workflow-conductor/SKILL.md`（Hard rules 短链 + revision）
- `CURSOR.md`（增量一行）
- 运行时副本：`~/.cursor/openspec-workflow`、`~/.zcode/openspec-workflow` 及 pinned skills

## 票

| ID | Title | What it delivers | 执行者 | Blocked by | Status | attempt | AS refs | Acceptance criteria |
|---|---|---|---|---|---|---|---|---|
| T01 | 权威文档三落点 | AGENTS 决策 + WORKFLOW 操作 + glossary 术语 | engineering-technical-writer | — | done | 1 | AS-TEH-1 | 三节标题可被 `rules_pack` 解析；内容含够用即停 / Aborted 规避；不新增 gate-id |
| T02 | core 包挂载 | rule-packs.json 锚点 + rule-packs.md 描述 | engineering-technical-writer | T01 | done | 1 | AS-TEH-2 | `rules_pack.py verify` PASS；core 含 AGENTS/WORKFLOW/glossary 三锚点 |
| T03 | 派生副本同步 | sdd/conductor revision + Hard rule #9；install-agent-runtime | engineering-technical-writer | T02 | done | 1 | AS-TEH-3 | `verify.py revision` PASS（标记 = 复算 revision）；`pinned-skills` PASS；Hard rules 含工具取证卫生短链 |
| T04 | 台账与证据收口 | workpad 命令+输出；DoD「运行时副本已同步」 | engineering-technical-writer | T03 | done | 1 | AS-TEH-4 | workpad 有 verify 命令+输出；环境戳非 `@nogit` 若可读 git |

## DoD（规则变更类）

- [x] 权威三落点已写且不互相复制决策/操作
- [x] core 规则包挂载；`rules_pack.py verify` PASS
- [x] 运行时副本已同步，且派生标记 `revision` 已更新为复算值（`eda8abd798d8`）
- [x] 不声称 hook Cursor Shell / 不新增假机械门禁

## W0

N/A（无跨 seam 基础设施；纯规则文档）

## implement-trace

整表 N/A：文档/配置 change，无实现票三动作源码路径。
