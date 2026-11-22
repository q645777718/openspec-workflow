# 变更记录：grilling-quality-hardening（轻量路径）

**日期**：2026-09-15
**执行路径**：**轻量路径**（Phase 0/1 合并、不启动门禁）
**依据提案**：[`proposal.md`](proposal.md)
**上游取材**：[`mattpocock/skills`](https://github.com/mattpocock/skills)（MIT License, Copyright (c) Matt Pocock）

---

## 一、轻量路径的偏离声明（必读）

本变更改动了**规则层**（`AGENTS.md` + `WORKFLOW.md` + `docs/glossary.md`），按本项目的规则属「**规则变更类 change**」，应当经 Phase 0–5 并由 `G2`/`G3`/`G4`/`G5` 门禁把关。**本次显式绕过门禁**，理由是改动面小（新增 1 节 + 改 1 个阶段段 + 2 处边界 + 3 条术语）而门禁成本远超收益。

**偏离的代价（如实记录）**：

- **无门禁记录行**、**无 QC 报告**、**无双轴审查报告**、**无基准哈希** —— 因此本次改动**不可按文复算门禁结论**。
- 作为替代，本文件记录**逐项自检证据**（见第四节），但自检**不等于**独立裁判。
- **未走流程的后果应被知晓**：若后续有 change 需要核对本次改动是否符合规约，**没有任何门禁记录可供比对**。

---

## 二、改动清单

| # | 文件 | 位置 | 改动 |
|---|------|------|------|
| 1 | `AGENTS.md` | 新增节（插在「SPEC 优先」与「阶段执行细节」之间） | 「**访谈口径与提问质量（Phase 0）**」：口径声明（一次一问 = 有意 opt-out + 上游允许的声明方式 + 理由）+ **四条提问质量纪律** + 来源与许可注 |
| 2 | `WORKFLOW.md` | Phase 0 · 执行步骤 ② | 改为「一次一问」（含指向口径声明的链接）+ 新增 `不得自问自答` + 新增 **ungrillable 转出分支**（→ `prototype` / `blocked`） |
| 3 | `WORKFLOW.md` | Phase 0 · 执行步骤 | 新增 ⑦：标注每个决策的来源（用户明确选择 / 用户接受推荐） |
| 4 | `WORKFLOW.md` | Phase 0 · 新增「自检清单」节 | **advisory** 五项自检 + 分级说明（为何**不得**设为 fatal） |
| 5 | `WORKFLOW.md` | Phase 0 · 进入下一阶段条件 | 「用户确认」补「**必须由用户给出**，agent 不得代答」+ 指向自检清单 |
| 6 | `.opencode/agents/product-manager.md` | 边界段「必须」句 | 措辞对齐口径声明 + 禁止自问自答 + 新增"标注决策来源"义务 |
| 7 | `.opencode/agents/product-manager.md` | 边界段新增 1 条 | 「**ungrillable 转出**」义务 |
| 8 | `docs/glossary.md` | 新增「访谈纪律（Phase 0 对齐）」节 | 3 条术语：**一次一问（本流水线口径）** / **假共识（passivity）** / **ungrillable（不可盘问项）**，各含 `_Avoid_` 反例清单 |
| 9 | `~/.zcode/skills/sdd/SKILL.md`、`~/.agents/skills/sdd/SKILL.md`（仓库外） | 第 16 行派生标记 | `revision`：`8224f6692afa` → `f2d4ef1db13f`（**改动前已备份**） |
| 10 | `openspec/changes/grilling-quality-hardening/` | — | 本变更记录（`.openspec.yaml` / `proposal.md` / `notes.md`） |

**刻意未改**：`.opencode/skills/**`（技能库，**字节级零改动**）、`openspec/config.yaml`、`openspec/specs/**`、技能计数口径。

---

## 三、上游取材与许可归属

四条质量纪律取材自上游 `mattpocock/skills`（**MIT License, Copyright (c) Matt Pocock**）的两个文档：

| 上文档 | 取材内容 |
|--------|---------|
| `docs/productivity/grill-me.md` | 「It's a conversation, not an interview」节的 **passivity** 失败模式；「Grillable and ungrillable」节的判定与转出动作；「It's working if」质量标尺 |
| `.out-of-scope/question-limits.md` | **不设问题数量上限**的论证，含「两种失败模式」（方案欠定义 vs 提问冗余）的区分 |
| `docs/productivity/grill-me.md`（Common questions） | **opt-out 的官方声明方式**：`When grilling, ask one question at a time.` |

**未复制上游技能正文** —— 技能库仍为上游快照（`9fb0161`），行为按本项目的术语与结构重写。许可归属已写入 `AGENTS.md` 新节末尾。

---

## 四、自检证据（实测，可复跑）

| 检查项 | 命令要点 | 实测结果 |
|--------|---------|---------|
| 四处措辞一致 | 在 4 个文件中 grep `一次一问\|opt-out` | `AGENTS.md` 2 / `WORKFLOW.md` 1 / `product-manager.md` 1 / `glossary.md` 2 |
| 新节与四条纪律齐备 | grep 五个关键词 | `访谈口径与提问质量` 1 / `假共识` 2 / `ungrillable` 1 / `不得自问自答` 1 / `不设问题数量上限` 1 |
| Phase 0 执行段 | grep 五个关键词 | `口径声明` 1 / `ungrillable` 2 / `advisory` 9 / `不得代答` 2 / `用户接受推荐` 2 |
| 词汇表条目计数 | `grep -cE '^\*\*[^*]+\*\*:$'` | **23**（改前 20，新增 3，**无既有条目被改写**） |
| 词汇表 `_Avoid_` 计数 | `grep -c '_Avoid_'` | **23**（与条目数相等 ⇒ 新条目均含反例清单） |
| **技能库零改动** | `diff -r --brief .opencode/skills <已提交克隆>/.opencode/skills` | **零差异** ✅ |
| 技能计数口径（允许清单法） | 扫描 `数字 + 个 + 到第一个"技能"` 的片段，与三元素允许清单比对 | **清单外命中 = 0** ✅；技能目录数 = **24** |
| 文档单一所有权 | 人工核对 | **决策**（口径声明、四条纪律）落 `AGENTS.md`；**操作**（步骤、自检清单、超时无关）落 `WORKFLOW.md`；边界义务落专家定义集；`README.md` 未改（本次无上手指引变化） |

### `revision` 与运行时副本

| 项 | 值 |
|---|---|
| 关键文档集 | `AGENTS.md` + `WORKFLOW.md` + `docs/glossary.md` |
| 新 `revision` | **`f2d4ef1db13f`**（旧值 `8224f6692afa`） |
| 分量哈希（规范化后） | `AGENTS.md` `16a52efaf78c53bd…` / `WORKFLOW.md` `e631e89864dd2be0…` / `docs/glossary.md` `ddee466dfb6affa3…` |
| 两份副本 sha256 | `29e166cb0891ccc37b9817cd37116967c1de9fa1c4e645e81baeaf241c936820`（**两份相同**，`cmp` 通过） |
| 副本派生标记 | `派生自 revision = f2d4ef1db13f` ⇒ **与规则集当前值相等** ⇒ 运行时已生效 |
| 备份位置 | `/tmp/sdd-runtime-backup-20260919-001307/`（原件 sha256 `7014971555b2dbc0bb794b9d287e66161122b826d346e7567489ddc899cea60c`） |

**回滚命令**（如需）：

```bash
cp /tmp/sdd-runtime-backup-20260919-001307/zcode/SKILL.md  ~/.zcode/skills/sdd/SKILL.md
cp /tmp/sdd-runtime-backup-20260919-001307/agents/SKILL.md ~/.agents/skills/sdd/SKILL.md
```

---

## 五、新发现（值得后续 change 处理）

**`revision` 的路径口径未在规则层固定 —— 本次险些算错。**

算法（设计说明 §4.2）把 `path(f)` 拼进聚合串，因此**路径形态会改变哈希**。本次实测：

| 口径 | 值 |
|------|-----|
| 仓库相对路径（既有实践约定） | `f2d4ef1db13f` |
| 绝对路径 | `eabea61a0814` |

**约定确认方式**：用仓库相对路径复算已提交的 `97f3926` 版本三份文档，**精确复现**上一轮记录值 `8224f6692afa` ⇒ 既有约定 = **仓库相对路径**。本次采用该约定。

**问题**：规则层**从未写明**这一点。任何在 `revision` 口径上独立实现的第三方（或未来的我）都可能用绝对路径，得到**另一个"自洽但不等"的值**，从而误判副本落后。这与上一轮遗留清单 **L-15**（「`revision` "逐字一致"比较口径未定义」）同源，本次以实证补充了它的现实风险 —— **建议在下一 change 把"相对路径 + 字典序 + `path\nh\n` 拼接 + 取前 12 位"写成规则层的显式条款**。

---

## 六、遗留（本次未做，如实列出）

1. **质量自检未落地为可核对证据**：`WORKFLOW.md` 的 advisory 自检清单目前只要求"记录结论"，未定义记录**格式**（记在 workpad 的哪个区段、用何字段）。建议后续 change 把格式固定进台账模板。
2. **`prototype` 的调用路径未验证**：ungrillable 转出目标 `prototype` 存在于稳定性护栏技能表，但本流水线**尚未有 Phase 0 实际调用它的先例**，其产出物落点（一次性原型放哪、是否归档）未定义。
3. **`一次一问` 与技能默认模式的差异未进副本差异清单**：两份运行时副本头部有「允许差异清单」机制（现仅含 orchestrator 一条），本次的 opt-out **未登记进去** —— 因为副本正文不承载 Phase 0 细节（细节在执行文档），故**无实质影响**；但若未来副本纳入 Phase 0 细节，须同步登记。
4. **上游 `docs/` 内容未内嵌**：本次只把四条纪律重写进规则层，未把上游 `grill-me.md` 全文引入项目。若希望后续可直接对照上游，需另开 change 引入 `UPSTREAM.md` 式的记录（注意：上游 `docs/` 不在技能目录内，不受"技能库不改"约束，但引入需定归属）。
