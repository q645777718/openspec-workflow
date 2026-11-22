# 提案：增强 Phase 0 访谈质量（grilling-quality-hardening）

**变更名**：`grilling-quality-hardening`
**执行路径**：**轻量路径**（Phase 0/1 合并、不启动门禁；偏离声明见 [`notes.md`](notes.md)）
**日期**：2026-09-15

---

## Problem Statement

Phase 0 的访谈能力存在**一处未裁定的口径冲突**与**四个缺失的质量机制**。

### （一）口径冲突（根因）

规则层与技能正文各说一套，且**从未被声明过**：

| 出处 | 原文 | 口径 |
|------|------|------|
| `.opencode/skills/grilling/SKILL.md:8` | 「**在一轮里问完整条 frontier**：给每个问题编号并附上你的推荐答案。然后等用户回答，再进入下一轮」 | 一轮多个 |
| 同文件 `:20` | 「_decisions_ 属于用户——**逐个交给他**，并等待」 | 一次一个（**技能自身即矛盾**） |
| `WORKFLOW.md:190` | 「② **一次一个问题**，走遍决策树」 | 一次一个 |
| `.opencode/agents/product-manager.md:483` | 「**必须**：**一次一问**（grilling 协议）」 | 一次一个 |

规则层已声明「技能正文不改写、方法是技能的权威」。因此规则层的"一次一问"是**一次未经声明的偏离** —— 它随时可能在同步上游、或新人接手时被判为"错误"并被改回整轮批量，而没有任何依据可以反驳。

上游当前版本的技能正文**同样含这两种表述**；其文档亦明确记录该偏离的**声明方式**：在使用方的指令文件中写一行 `When grilling, ask one question at a time.`。本变更即补上这行声明的落地。

### （二）四个缺失的质量机制

现有能力回答了"**怎么问**"（design tree + frontier + 收敛判据 + 事实/决策二分），但没有回答"**问坏了怎么办**"：

1. **无假共识防护** —— 用户对几十个问题一路点头时，没有任何信号与规定动作。
2. **无 ungrillable 判定** —— 靠谈话无解的问题会被反复改写问法硬聊，这是会话膨胀与范围失控的主要来源。
3. **无「agent 自问自答是 bug」的显式纪律** —— 现有"事实自查"表述容易被扩大解释成"可以自己回答决策问题"。
4. **无问题数量的处置口径** —— 易以"问题太多"为由草率收工，或用"设个上限"这种错误手段治本。

## Proposed Solution

**只在规则层补，绝不动技能正文**（遵守既有裁决：技能库为上游快照、字节级不改）：

1. **`AGENTS.md`** 新增「访谈口径与提问质量（Phase 0）」节 —— 口径声明（一次一问 = 有意 opt-out，含上游允许的声明方式与理由）+ 四条质量纪律。
2. **`WORKFLOW.md`** Phase 0 执行段 —— 步骤 ② 指向口径声明、新增 ungrillable 转出分支、新增 **advisory** 自检清单、退出条件补"用户确认不得代答"。
3. **`.opencode/agents/product-manager.md`** 边界段 —— 措辞对齐口径声明 + 新增 ungrillable 转出义务 + 禁止自问自答。
4. **`docs/glossary.md`** —— 新增 3 条机制术语（一次一问 / 假共识 / ungrillable），各含 `_Avoid_` 反例清单。

## 为何不参考用户指定的 grillme-skill

用户指向 [`KAIXUAN-zhang-bot/grillme-skill`](https://github.com/KAIXUAN-zhang-bot/grillme-skill)。核查结论：**照抄它是降级**。

事实：该仓库仅 3 个文件（`LICENSE` / `README.md` / `SKILL.md`）、13 star、0 issue/PR、5 个提交集中在 2026-07-22 的 8 分钟内且**此后从未更新**。内容是上游 `mattpocock/skills` 的中文重排，且**冻结在上游 2026-07-16 已废弃的旧版**，并**丢失**了上游三个关键部件：`domain-modeling` 的 5 条盘问手法、收敛判据（frontier 为空）、以及 passivity / ungrillable 两个失败模式警告。

本项目**已内嵌更新的上游版本**（`grilling/SKILL.md:8` 即 rounds/frontier 机制）。故本次取材改自**上游 `mattpocock/skills`**（MIT、26 万 star、仍在维护）。

## Capabilities

| capability | 内容 |
|-----------|------|
| `grilling-dialect` | 访谈口径的显式声明（消除未经声明的偏离） |
| `grilling-quality` | 四条提问质量纪律 + Phase 0 advisory 自检清单 |

## Impact Analysis

**受影响文件**：

- `AGENTS.md`（新增一节，决策性内容）
- `WORKFLOW.md`（Phase 0 执行段，操作性内容）
- `.opencode/agents/product-manager.md`（边界段 2 处）
- `docs/glossary.md`（新增 3 条术语）
- 两份运行时副本（`~/.zcode/skills/sdd/SKILL.md`、`~/.agents/skills/sdd/SKILL.md`）的派生标记 `revision`

**不受影响（本次刻意不碰）**：

- `.opencode/skills/**` —— 技能库**字节级零改动**
- 技能计数口径（仍 24 = 19 + 5）与 `V4-R2-1` 允许清单 ⇒ **不触发 G2 drift**
- `openspec/config.yaml`、`openspec/specs/**`

**风险**：

1. **轻量路径偏离** —— 本变更属"规则变更类 change"，按规则应走 Phase 0–5；本次显式绕过门禁，无可复算的门禁记录。已在 `notes.md` 声明该偏离与理由。
2. **advisory 自检可能被忽视** —— 故把可核对信号设计成"每个决策标注「用户明确选择」/「用户接受推荐」"，使其至少**留痕可查**，而非纯口号。
3. **`revision` 变化 ⇒ 运行时副本需重同步** —— 用户已授权同步；未授权时按规则降级 advisory 并显式声明"本变更在运行时不生效（死文档状态）"。

## Alternative Approaches Considered

| 方案 | 结论 | 理由 |
|------|------|------|
| 照抄 `grillme-skill` | **否** | 上游的过时精简版，内容**少于**本项目现有，属降级 |
| 新增自有 `grillme` 技能目录 | **否** | 打破计数口径 24 = 19 + 5，需改 `V4-R2-1` 允许清单 ⇒ 触发 G2 drift 重过；且与现有 `grilling` / `grill-with-docs` 职责重叠，属投机性抽象（与项目约束「Simplicity is a project constraint」相抵） |
| 改技能正文（把口径写进 `grilling/SKILL.md`） | **否** | 违反既有裁决（技能库 = 上游快照、字节级不改）；且下次同步上游即被覆盖，等于制造必然冲突 |
| 改为"一轮问完整条 frontier"（跟随技能默认） | **否** | 用户裁定保留一次一问；上游亦明确记录该 opt-out 的合法性，故保留是**有据**而非违规 |
| 把质量自检清单设为 `fatal` 门禁项 | **否** | 项目实证教训②：判据必须能被第三方用命令复跑。而"用户是否假共识"是主观判断，设成 fatal 会造出一条永远无法复算的门禁 —— 正是上一轮反复暴露的缺陷类型 |
| 只修口径矛盾、不补质量机制 | **否** | 两者同源（都属"访谈质量无判据"），只修前者等于留下"用户点头就过"的空档 |
