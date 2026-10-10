# Design: completion-verification — 完成判定

**Change**: `completion-verification`  **Status**: designed
**Owner**: Phase 1 `engineering-software-architect`（协同：`testing-acceptance-author`）
> 本文件允许出现文件路径；规约遵守架构师边界（无路径/代码）。

## 1. 问题与约束
三条硬约束决定形状：**可复跑优先**（可机械者才 fatal）、**单一权威落点**（`verified` 的写权只有一个出处）、**零运行时依赖**（不引入 LHH 代码）。

## 2. Seam 与深模块
- **Seam** = 「一条 `pass` 结论是否成立」这个判定点（位置：阶段出口 / 门禁裁决）。
- **Interface**（小面积）：`admit(gate, 被审产物集, 结论, 证据, verified) → { ok | unsound(门) | unverified }`。
  - `ok`：五门同时成立；`unsound(门)`：证据/自洽/完整/对齐任一不过；`unverified`：独立验证位非 true。
- **删除测试**：删掉这个 seam ⇒「完成是不是真的」散落到每份报告的散文里（「我核对过了」），不可机械核对 —— 正是 C1 的现状。保留。
- **两个 adapter（真 seam 的证据）**：① 人 adapter（裁判逐门核对）；② 脚本 adapter（校验器判 `verified` 列 + 差集）。

## 3. 五门的判定锚（可机械 vs 主观）
| 门 | 判定锚 | 分级 |
|---|---|---|
| 证据 | 被审产物集含「命令 + 输出」行 | fatal（存在性） |
| 独立 | 判定者 ≠ 产出者（角色分野） | fatal（结构） |
| 自洽 | 声明 `pass` 时规约内无未判通过的 `fatal` 项 | fatal（集合差集） |
| 完整 | 成员集 ↔ 基准覆盖集差集被申报行覆盖 | fatal（集合差集） |
| 对齐 | SPEC 优先（实现 ⊆ 规约，且不冲突） | fatal（既有机制） |
| 证据**强度** / oracle **独立性** | —— | **advisory**（不可复算） |

## 4. API / Contract 变化
无代码 API。规则侧：台账门禁记录行 **7 列 → 8 列**（新增 `verified`）；校验器台账子命令增校验。

## 5. Data Model 变化
台账门禁记录行的列集变化（模板 + 校验器）；**不新增产物类**，`verified` 作用于既有门禁记录行。

## 6. Migration
既有已归档 change 的台账**不追溯**（只读）；新 change 起适用。既有门禁记录行缺 `verified` 列时，校验器按「行无效」报（与 `baseline-hash` 缺失同等）—— 归档目录不纳入扫描，故历史不受影响。

## 7. 备选方案
见提案 §5（否决：并入 gate-quality / 做成 config 字段 / 加权打分 / 强度设 fatal / 搬 LHH 代码）。

## 8. 文件级落地映射（供契约）
| 资产角色名 | 具体落点 | 性质 |
|---|---|---|
| 新 capability 规约 | `openspec/changes/completion-verification/specs/completion-verification/spec.md` | 新增 |
| 规则文档 | `AGENTS.md`（门禁分级段 + 台账写入权分工） | 更新 |
| 执行文档 | `WORKFLOW.md`（阶段进入协议 / 各 fatal 门禁 exit criteria / Phase 2 清单 / Phase 4 排他声明） | 更新 |
| 词汇表 | `docs/glossary.md` | 更新（4 术语） |
| 台账模板 | `.superpowers/sdd/progress.md` | 更新（加 `verified` 列） |
| 校验器 | `scripts/verify.py` | 更新（check_workpad + 2 坏样本） |
| 运行时协议 | zcode `~/.zcode/skills/openspec-sdd/` + cursor `~/.cursor/skills/openspec-workflow/` | 需授权同步 |
