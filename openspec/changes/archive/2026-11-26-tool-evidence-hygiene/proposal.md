# Proposal: tool-evidence-hygiene

## Why

Agent 在已用 `Read`/`Grep`/`Glob` 得到结论后，仍开多余 Shell（`ls` / `git remote`）做「溯源确认」；遇 Cursor `failed to spawn: Aborted` 时空等/连环重试，造成卡顿与假取证。需在规则层固化取证卫生，并经 core 规则包每阶段注入。

## What Changes

- `AGENTS.md`：新增「工具取证卫生（硬约束）」决策节（不新增 gate-id，不改分级）
- `WORKFLOW.md`：新增跨阶段「工具取证卫生（Shell / 脚本触发前）」操作节
- `docs/glossary.md`：增收「工具取证卫生」及相关术语
- `openspec/ext/rule-packs.json` + `docs/ext/rule-packs.md`：core 挂载上述 AGENTS/WORKFLOW 锚点
- 派生入口 `runtime-skills/sdd` / `workflow-conductor`：Hard rules 短链 + revision 同步
- `CURSOR.md`：增量一行

## Out of Scope

- 不 hook Cursor Shell / 不修 `spawn Aborted` 根因
- 不新增观察 Agent 工具调用的假机械门禁
- 不写入目标仓 user rule / `.cursor/rules`（权威在本规则集；靠安装副本生效）

## Impact

- 规则变更类；DoD 须含运行时副本已同步且派生 `revision` 已更新
- 各阶段经 `flow_gate` → `compose_pack` 常驻带上本条
