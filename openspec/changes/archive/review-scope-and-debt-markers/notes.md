# 变更记录：review-scope-and-debt-markers（轻量路径）

**日期**：2026-09-19
**执行路径**：**轻量路径**（不启动门禁）
**依据提案**：[`proposal.md`](proposal.md)
**机制灵感**：[`DietrichGebert/ponytail`](https://github.com/DietrichGebert/ponytail)（MIT）—— **未复制代码或文本，为独立实现**

---

## 一、轻量路径的偏离声明

第 **4** 次轻量路径。**但本次刻意不碰规约集** —— 上一 change（`bidirectional-criterion-samples`）刚触及规约集且未过门禁，我当时记录的建议是"下一次触及规约集的改动应走完整流水线"。**选择把 ④⑤ 落在规则层 / 专家定义集 / 工具层，就避开了那个问题**：本次没有修改任何"门禁的判据来源"，因此不累积"标准被无裁判修改"的新偏离。

**仍未消除的**：本次改动仍属"规则变更类 change"（改了 `AGENTS.md` / `WORKFLOW.md`），**无门禁记录、无 QC、无独立审查**。替代物 = 可复跑校验器（6 项检查）+ 3 条新 selftest 用例。

## 二、改动清单

| # | 文件 | 改动 |
|---|------|------|
| 1 | `AGENTS.md` | 新增两节（决策层）：**审查范围的排他声明（Phase 4 必填）**、**刻意简化的可收割标记（Phase 3 纪律）** |
| 2 | `WORKFLOW.md` | Phase 4：产出段 +1 条、新增子节「审查范围的排他声明（报告必含）」；Phase 3：新增子节「刻意简化的标记（实现时必做）」 |
| 3 | `engineering-code-reviewer.md` | 边界段 +1 句（④：每轴「本轴未覆盖」段 + 结论范围声明 + 单轴声明） |
| 4 | `engineering-backend-architect.md` | 边界段 +1 句（⑤：`ceiling:` + `upgrade:` 成对；缺 `upgrade` 视为腐烂） |
| 5 | `engineering-frontend-developer.md` | 同上 |
| 6 | `scripts/invariants.json` | 新增 2 个**按文件限定作用域**的不变量类（`review-scope-declaration` / `simplification-marker`）+ `files` 字段 |
| 7 | `scripts/verify.py` | `check_experts` 支持 `files` 作用域（作用域外文件不设义务、不计失败）；报告标注「仅 N 个文件承担」；新增 **3** 条 selftest 用例 |
| 8 | 两份运行时副本（仓库外） | 派生标记 `revision`：`37ab7aa69b02` → `eea09d9b5030`（**改动前已备份**） |
| 9 | `openspec/changes/review-scope-and-debt-markers/` | 本变更记录 |

**刻意未改**：`.opencode/skills/**`、**`openspec/specs/**`（规约集）**、`openspec/config.yaml`、其余 9 个专家定义文件。

## 三、设计决定：「按文件限定作用域」的不变量类

前五类不变量句是**全员适用**的（12/12），因此规约要求"不适用的文件必须写不适用 + 理由 + 义务归属"。但：

- ④ 只对**出审查报告的角色**有意义（1 个文件）；
- ⑤ 只对 **Phase 3 的实现角色**有意义（2 个文件）。

若照搬"全员适用"，需给其余 **9–11** 个无关文件各写一段"不适用" —— 属**为对称而制造噪声**。故给不变量清单加 `files` 字段：**作用域内承担义务并受核对，作用域外不设义务**。工具报告会标注作用域（`仅 1 个文件承担` / `仅 2 个文件承担`），使作用域本身可见。

## 四、自检证据（可复跑）

### `python3 scripts/verify.py experts`（含 2 个新类）

```
专家文件数 = 12
类 gate-grade: 12/12 命中（措辞变体 4 种）
类 blocked-brief: 12/12 命中（措辞变体 1 种）
类 rework-mode: 12/12 命中（措辞变体 2 种）
类 ledger-write-scope: 12/12 命中（措辞变体 1 种）
类 review-response: 12/12 命中（措辞变体 2 种）
类 review-scope-declaration: 1/1 命中（仅 1 个文件承担）（措辞变体 1 种）   ← 本次新增
类 simplification-marker: 2/2 命中（仅 2 个文件承担）（措辞变体 1 种）     ← 本次新增
```

### `python3 scripts/verify.py all` / `selftest`

```
✅ 6/6 通过（revision / copies / skills / experts / skill-count / specs）
```

新增并被抓住的坏样本（selftest 总用例数已达 **13**）：

```
✅ selftest 抓住：删掉审查员的排他声明 → experts 必须失败
✅ selftest 抓住：删掉实现专家的 upgrade 键（标记腐烂）→ experts 必须失败
✅ selftest 抓住：删掉作用域内专家的简化标记整句 → experts 必须失败
```

### `revision` 与副本

| 项 | 值 |
|---|---|
| 新 `revision` | **`eea09d9b5030`**（旧值 `37ab7aa69b02`） |
| 两份副本 sha256 | `47410918a08ab046df40c579e7793e155bc0cc61547c79911468ee37f4a3288d`（**两份相同**） |
| 备份位置 | `/tmp/sdd-runtime-backup-20260919-003810/` |

**本次副本同步改用 Python 正则整组替换**（上一 change 用 `sed` 时因 `$OLD` 含反引号而吃掉了标记的反引号，已如实记录在上一 change 的 `notes.md`；本次不再使用 shell 拼接）。

**回滚命令**：

```bash
cp /tmp/sdd-runtime-backup-20260919-003810/zcode/SKILL.md  ~/.zcode/skills/sdd/SKILL.md
cp /tmp/sdd-runtime-backup-20260919-003810/agents/SKILL.md ~/.agents/skills/sdd/SKILL.md
```

## 五、遗留（如实列出）

1. **④ 的"不得照抄模板"无机械判据** —— 工具只核对"声明存在且含 ≥1 个类别词（正确性缺陷 / 安全漏洞 / 性能退化）"。**照抄是语义问题，无法机械判定**，按本项目实证教训②不得设为 fatal。若要更强的保障，只能靠 Phase 4 的人工审查 —— 而那正是本次要防止"被误读"的对象，存在循环依赖，如实记录为**已知局限**。
2. **⑤ 在本仓库内无法自证** —— 规则集不含被简化的实现代码，工具只能核对"两个实现专家的边界句存在"。**该纪律的实际效果要在目标项目才可观察**。建议：首个使用本模板并产生 `ceiling:` 标记的目标项目，回来在 `notes` 里记一次真实收割结果（合规行数 / 缺 `upgrade` 行数），以验证该标记约定在实践中是否可 grep（例如各语言的注释符差异、跨行写法是否会漏检）。
3. **`files` 作用域只支持文件名单** —— 若将来某类需按"阶段"或"能力"限定，需再扩展 `check_experts`。本次未做（避免投机性灵活性）。
4. **`ceiling:` / `upgrade:` 的键名可能与目标项目既有约定冲突** —— 若目标项目已用 `ceiling` 表示别的意思，会误收割。建议在首次应用于目标项目时确认无冲突（或允许项目在规则层覆盖键名 —— 本轮**未**提供覆盖机制，避免投机性灵活性）。
5. **轻量路径累计 4 次** —— 其中 1 次触及规约集。**再次重申**：下一次触及规约集的改动，建议走完整 6 阶段流水线。

## 六、与 ponytail 的关系（许可与边界）

- **借机制不借内容**：范围排他声明、`ceiling`+`upgrade` 债务标记与 `no-trigger` 腐化判定、`files` 作用域化的不变量核对 —— 均为**工程思路**，以本项目的中文术语与结构**独立实现**，未复制其代码或文本。
- **未引入的**：其 `ponytail-debt` / `ponytail-review` / `ponytail-audit` 等 skill 本体、hooks 与多宿主适配层、编码纪律本体（懒惰阶梯 / `lite|full|ultra` 档位 / 平台原生查找表）。
- **对其主张保持距离**（与上一 change 一致）：其头条数字的独立复现一死一相反，最关键的方法论批评未被作者回应，核心质量标尺在安全路径上有未修缺陷。**只取其工程机制，不引其结论。**
