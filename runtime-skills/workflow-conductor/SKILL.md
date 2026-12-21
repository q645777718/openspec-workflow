---
name: workflow-conductor
description: >-
  已废弃别名（deprecated alias）：唯一主入口是 /sdd，本技能只为旧书签与旧口令保留，
  读到即等价于收到 /sdd。Use when the user runs /workflow-conductor, or says
  启动工作流 / 开始变更 / 主 agent — then load runtime-skills/sdd/SKILL.md and follow it。
  不再提供独立的专家配对叙事（ADR-0005 已改造为命令式动态派发）。
disable-model-invocation: true
icon: rocket
color: blue
---

# /workflow-conductor（已废弃别名）

**唯一主入口 = `/sdd`。** 本技能不含独立实现：收到 `/workflow-conductor` 后，
立即按 `runtime-skills/sdd/SKILL.md` 执行，命令面统一走 `osw`（`new` → `state advance`
→ `check` → `verify`）。

## 为什么废弃

原叙事是「常驻派发表 + 专家配对」（Phase 0–5 各绑一个专家人设、启动前 Read 边界文件）。
ADR-0005 已用**命令式动态派发**取代常驻派发表，`/sdd` 是唯一前台：专家改为按需加载
（8 个常驻 / 9 个 archive），门禁与状态机由 `osw` + `verify.py` 强制。保留旧叙事会让
agent 按已废弃模型派活，因此本文件只留转发。

## 若你确实需要旧的口径

- 阶段与门禁定义：`WORKFLOW.md`（权威）
- 状态机与完成判定：`AGENTS.md` + `docs/glossary.md`
- 机器可读规则包与瘦身档：`openspec/ext/rule-packs.json`、`docs/ext/rule-packs.md`

不要从本文件推断派发规则；它已不再是规则来源。
