# Proposal: completion-integrity-judge — 完整性对账的机械判据

**Change**: `completion-integrity-judge`  **路径**：完整流水线（触及规约集）

## 1. Problem
`completion-verification` R3 规定「被审产物集成员的删除/改名须申报，未申报 ⇒ drift」，但**该条目前只有声明、没有判据** —— 属原理上限 ③ 之外的另一处空白：`verify.py` 的 `check_workpad` 只比**聚合哈希**（任何改动都报 generic drift），**不能**分别识别「删除 / 改名」并核对**申报**。

## 2. Proposed Solution
给 `completion-verification` 新增 **R5**，把 R3 落成机械判据：
- 台账模板新增固定段 **`### 申报（删除 / 改名）`**（申报载体）；
- 新增 **`verify.py completion`** 子命令：活动 change 按 `status` 校验**必需产物集**；**缺失且未被申报段覆盖 ⇒ FAIL**；并复核门禁行 `verified`；
- 命令表加该行（判据可达性义务）；分级：存在性/覆盖 = fatal，**理由合理性 = advisory**；坏样本 2 条（移除必需产物未申报 ⇒ FAIL；申报未覆盖 ⇒ 仍 FAIL）。

## 3. Impact
| 资产角色名 | 改动 |
|---|---|
| 本 change 的规约集 | **更新** `completion-verification`（delta：R5 + AC7 + `V11-R5-1` + 样本 + DoD 行） |
| 台账模板 | 新增 `### 申报（删除 / 改名）` 段 |
| 执行文档 | 命令表加 `completion` 行；台账纪律提「删除/改名须申报」 |
| 规则文档 | 完成判定小节补「对账由 `completion` 子命令判定」 |
| 词汇表 | 新增术语 `申报（删除 / 改名）` |
| 校验器 | 新增 `completion` 子命令 + 夹具补 `.openspec.yaml`/`tasks.md` + 2 坏样本 |

**不改**：技能库正文、归档、ADR、`CONTEXT.md`、领域模板、门禁表。**不新增**：阶段/专家/门禁/产物类。

## 4. 源条目 & 映射
- `D1`：R3 只有声明、无判据 → 本次纳入（R5 + `completion` 子命令）。
- `D2`：`check_workpad` 只比聚合哈希，不能识别删除/改名与核对申报 → 本次纳入（R5 分类核对）。

## 5. 原理上限登记
- ① 「必需产物集」按 `status` 推定，**可能过宽或过窄** —— 触发条件 = 出现漏判/误判的实证；
- ② 申报**理由的合理性**无机械判据（advisory）；
- ③ rename 与 delete 在文件系统层面同构（都表现为「旧成员缺失」），本 change **不区分**二者，统一按「缺失 + 申报覆盖」判定。

## 6. Alternative
| 方案 | 否 | 理由 |
|---|---|---|
| 建新 capability | 否 | 机制属 `completion-verification` R3 的**落地**，不是新概念 |
| 记录 per-member 清单（新增产物类） | 否 | 需四重声明 + 新产物类；本次用「必需产物集 + 申报段」达成等价目的，代价小 |
| 把申报理由合理性设 fatal | 否 | 不可复算 |
