# Proposal: completion-verification — 完成判定（真完成 vs 假完成）

**Change**: `completion-verification`
**执行路径**：**完整流水线**（触及规约集）

## 1. Problem Statement

本流水线把「验证过的才算数」奉为纪律（`gate-quality` R7 双向样本、`criterion-authorship` 裁判独立性、`test-quality` 可证伪证据），但**门禁判 `pass` 时，结论仍可能只是「声称完成」**。三处实测缺口：

| # | 缺口 | 实测 |
|---|---|---|
| C1 | **没有「证明 vs 声明」的独立开关** | 门禁记录行有 `baseline-hash`（产物没被动过的证据），但**没有**一个「五门已逐门核对」的布尔位 → 一个 truncated/手写的报告也能让门禁「pass」 |
| C2 | **没有自洽守卫** | 可以一边判 `pass`、一边在被审产物集里留着未判通过的 `fatal` 验证项 |
| C3 | **drift 只查上游，不查实现产物被删/改名** | `state-machine-semantics` 的 drift 比对的是「上游门禁通过时的基准哈希」；执行者**删掉验收物/改 golden** 后声称完成，**无判据**能抓 |

**共同后果**：一个 change 可以「通过」而实际未完成。这正是 LongHorizon-Harness 用 `completion_satisfied` 布尔位、`_apply_acceptance_constraint_guard`、`integrity_status` + 删除对账所堵住的三条路径（见 `完成判定` 分析）。

## 2. Proposed Solution

新增 capability `completion-verification`，把「完成」从**一句话**改成**五门合取**，并给门禁记录行加一个**独立验证位**：

| # | 动作 | 落点（资产角色名） |
|---|------|------|
| A | 定义**五门合取**（证据 / 独立 / 自洽 / 完整 / 对齐）；`pass` 不得表述为「没有问题」 | `completion-verification` R1 |
| B | 台账门禁记录行新增必填列 **`verified`**（`{true,false}`）；**裁判判定 / 主 Agent 写入 / 执行者不可写**；`pass` 且 `verified != true` ⇒ 门禁不成立 | R2 + 规则文档写权分工 + 台账模板 |
| C | **完整性对账**：被审产物集成员被删除/改名**须申报**，未申报 ⇒ `drift`（**复用**既有 drift，不新增机制） | R3 |
| D | **分级严格二分** + 报告必含 **`limitations` 段**（登记未解决的未知） | R4 + 执行文档 |
| E | 校验器**台账核对子命令**校验 `verified`（存在 + 取值域 + `pass` 行必须 `true`） | 校验器 |

**E 是关键**：否则又是一条「要求了但没人核」的死条款。

## 3. Requirements

| R | 内容 | 分级形态 |
|---|------|---------|
| R1 | 五门合取；`pass` 表述受限 | 定义完整性 = **fatal** |
| R2 | 台账 `verified` 必填列 + 写权 + `pass` 且非 true ⇒ 门禁不成立 | **fatal** |
| R3 | 删除/改名未申报 ⇒ `drift` | **fatal** |
| R4 | 机械项 fatal / 主观项 advisory + `limitations` 段 | **fatal**（分级与段存在性） |

## 4. Impact Analysis

| 文件（资产角色名） | 改动 |
|---|---|
| 本 change 的规约集 | **新增** 1 份 capability 规约 |
| 规则文档 | 门禁分级段新增「完成判定」小节；台账写入权分工补 `verified` 列 |
| 执行文档 | 阶段进入协议的门禁记录行字段补 `verified`；各 `gate fatal` 的 exit criteria 补「写入 `verified`」；Phase 4 排他声明补「`limitations` 段」；Phase 2 清单补「五门合取」一项 |
| 词汇表 | **新增** 4 条术语：`完成判定` / `独立验证位` / `完整性对账` / `limitations 段`（各含 `_Avoid_`） |
| 台账模板 | 门禁记录表新增 `verified` 列 + 说明 |
| 校验器 | 台账核对子命令增校验 `verified` + 2 条 selftest 坏样本 |
| 运行时副本 | 派生标记 `revision` 更新（需用户显式授权；未授权按降级条件） |

**不改动（冻结）**：技能库正文、只读归档、`docs/adr/`、`CONTEXT.md`、领域模板、`openspec/config.yaml` 门禁表（`verified` 是台账列，不是门禁字段）、其余 capability 正文。
**不新增**：阶段数（6）、专家数（13）、产物类、门禁条目。

**风险**：① `verified` 若被当作「结论的复述」而非「逐门核对的独立位」，会退化为形式列 —— 用 R1 的自洽门与 R4 的 `limitations` 段约束；② 「证据强度」不可复算，**必须**留在 advisory（不可设 fatal）。

## 5. Alternative Approaches Considered

| 方案 | 结论 | 理由 |
|---|---|---|
| 把五门直接塞进既有 `gate-quality` | **否** | `gate-quality` 已承载 8 条 Requirement（preflight/分级/超时/矩阵/DoD/表态/双向样本/R8），再塞会淹没其单一主题；且「完成判定」是**独立轴**（判据质量 vs 完成证明） |
| 把 `verified` 做成 config.yaml 的门禁字段 | **否** | 它是**台账记录行的列**（每行一个结论），不是门禁的静态声明；放进 config 会造第二定义点 |
| 用「打分 / 加权」代替五门合取 | **否** | 加权不可机械核对，且允许「凑分通过」= 假完成。合取才是可判真假的 |
| 把「证据强度」设成 fatal | **否** | 不可复算 ⇒ 违反「证据形态（可复跑优先）」，造出永远无法复算的门禁 |
| 直接引入 LongHorizon-Harness 的代码 | **否** | 它是驱动真实 agent 进程的运行时 harness；本流水线是零运行时依赖的文档规则集。**借鉴机制，不搬代码** |

## 6. 源材料条目清单（机器可读）

- `C1`：门禁记录行缺「证明 vs 声明」的独立开关。
- `C2`：无自洽守卫（可一边 pass 一边留 open fatal）。
- `C3`：drift 不覆盖「实现产物被删/改名」。

## 7. 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|---|---|---|---|
| C1 | 缺独立验证开关 | 本次纳入 | 本 change 的 T01（R1/R2 + `verified` 列 + 校验器判据） |
| C2 | 缺自洽守卫 | 本次纳入 | 本 change 的 T02（R1 自洽门 + Phase 2 清单项） |
| C3 | drift 不覆盖实现产物删除 | 本次纳入 | 本 change 的 T01（R3 完整性对账，复用既有 drift） |

## 8. 原理上限的显式登记（不得表述为已由判据覆盖）

| # | 原理上限 | 触发条件 |
|---|---|---|
| ① | **oracle 本身可能错** ⇒ 「证据门」通过仍可能错 | 出现「证据齐备但期望值由实现同法算出」的实证时，升格为独立议题 |
| ② | **规约本身可能错** ⇒ 全体「真完成」皆假 | 由 `gate-quality` R7 的 `B-` 样本承接；本条不重复 |
| ③ | **「证据强度 / oracle 独立性」无机械判据**（只判存在性） | 出现「证据存在但强度不足仍放行」的实证时 |
| ④ | **未登记的未知** | 由 R4 的 `limitations` 段承接；登记依赖执行者自觉 |

## 9. 显式范围外

| 议题 | 处置 |
|---|---|
| 各阶段 exit criteria 的**逐条机械判据** | 本次只做「写入 `verified`」这一条可机械；其余保持人工核对 |
| 运行时副本同步 | 需用户显式授权；未授权按降级条件 |
| 引入 LHH 代码 / 变异引擎 | 显式不做（零依赖纪律） |
