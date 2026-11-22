# 提案：建立可复跑校验器 + 不变量金丝雀（reproducible-verification）

**变更名**：`reproducible-verification`
**执行路径**：**轻量路径**（不启动门禁；偏离声明见 [`notes.md`](notes.md)）
**机制灵感来源**：[`DietrichGebert/ponytail`](https://github.com/DietrichGebert/ponytail)（MIT）的 `scripts/check-rule-copies.js` —— **未复制其任何代码或文本，为独立实现**
**日期**：2026-09-19

---

## Problem Statement

### （一）判据的证据形态是"人工临场命令 + `/tmp`"，等于不存在

本流水线的机械判据（`revision` 复算、副本逐字节一致、技能库字节级未改、12 个专家边界段不变量、技能计数允许清单法）目前**只有"验证方式"文字、没有工具**：

| 事实 | 证据 |
|------|------|
| 仓库内**没有任何校验脚本** | 全仓仅 1 个 `.sh`（上游 `diagnosing-bugs` 的技能模板）；`package.json` **无 `scripts` 字段**；无 CI |
| 证据落在临时目录且已清理 | `workpad.md`（脚本在 `/tmp/sdd-fix/`、`/tmp/sdd-verify/`）；`review-spec.md` 的 💭-16「**AC 的证据不可在仓库内复现**」 |
| **项目自己已登记该缺口** | 归档 `review-report.md` 的 **L-12**：「跨 change 只读基线缺失：'字节级未改 / 空差异'类证据落在 `/tmp` 且已清理；`revision` 复算脚本在运行时不可用」 |

### （二）12 个专家边界段的不变量没有清单产物、没有比对工具

规则层与规约层规定了四类句（`doc-config-governance` R4）+ 第五类（`gate-quality` AC8），并以 **fatal** 核对。但：

- **无精确短语清单产物**（只有散文式类目）。
- **无比对工具** —— 每次靠临时 grep，关键词现选（`review-report.md` 用 `审查意见`，`review-standards.md` 用类目名）。
- 实测只有 **1/5 类句子逐字一致**（`台账写入权范围` = 12 份同一字符串），其余按角色分叉（`门禁分级` 实测 4–10 种措辞、`返工模式` 2 种、第五类 5 种合法形态）。
- **该缺口的代价已经发生过**：`gate-quality` AC8 的专家侧要求曾在同一 change 内**无人交付、且连校验行都没有**，事后靠 Phase 4 人工发现（记为 🔴）。

## Proposed Solution

1. **`scripts/verify.py`** —— 单一入口校验器（Python 3 标准库，**零依赖**）。8 个子命令：`all` / `revision` / `copies` / `skills` / `experts` / `skill-count` / `record-skills` / `selftest`。
2. **`scripts/invariants.json`** —— 机器可读的金丝雀清单。**双轨比对**：可逐字比对的用 `byte-identical`，按角色分叉的用 `canary`（`all_of` 全中 + `any_of` 命中 ≥N）；工具**报告命中了哪个变体**，使漂移可见而非只给布尔值。
3. **`scripts/baselines/skills.sha256`** —— 技能库基线快照，使「技能库字节级未改动」从**单 change 内**变为**跨 change 可复验**（L-12 的修法）。
4. **`package.json` 新增 `scripts` 字段** —— `verify` / `verify:selftest` / `verify:record-skills` 三个入口。
5. **规则层挂钩**：`AGENTS.md` 新增「**证据形态（可复跑优先）**」决策节；`WORKFLOW.md` 的「门禁质量」节新增「核对入口」操作小节。
6. **`README.md`** 环境要求补 `Python 3`（**可选**）—— 诚实登记本轮引入的新运行时依赖。

## 防第二定义点（关键设计约束）

`scripts/invariants.json` **只承载「已落成的措辞」，不定义"应该有哪些类"**：

- 类目的权威落点仍是 `doc-config-governance` R4（四类）与 `gate-quality` AC8（第五类）。
- **改类目 → 改规约集；改措辞 → 才动该文件。**
- 该约束已写进 `invariants.json` 的 `_note` 字段与 `WORKFLOW.md` 的核对入口小节。

## 量具自证（借用 ponytail 的 `--selftest` 思路）

**一个检测不出问题的检查器毫无价值。** `selftest` 子命令会：

1. 造一份**好样本**夹具（完整可校验的仓库副本）→ 断言**全部检查通过**；
2. 逐项造**坏样本**并断言**对应检查必须失败**：破坏 `台账写入权范围` 整行 / 移除"不适用"文件的义务归属句 / 插入清单外技能计数 / 改动技能库一个字节 / 篡改副本派生标记 / 让两份副本不一致。

**它是工具自身的属性，不是新增的门禁条款** —— 因此不牵动规约集、不触发 `G2` drift。

## Capabilities

| capability | 内容 |
|-----------|------|
| `reproducible-verification` | `scripts/verify.py`（5 类判据 + 基线记录 + 量具自证）+ 基线快照 + `package.json` 入口 + 规则层纪律 |
| `boundary-invariants-canary` | `scripts/invariants.json` 双轨清单 + `experts` 检查的变体可见性 |

## Impact Analysis

**受影响文件**：

- 新增：`scripts/verify.py`、`scripts/invariants.json`、`scripts/baselines/skills.sha256`
- 修改：`package.json`（`scripts` 字段）、`AGENTS.md`（新增一节）、`WORKFLOW.md`（新增一小节）、`README.md`（环境要求一行）
- 仓库外：两份运行时副本的派生标记 `revision` → `c50df38e4d45`

**不受影响（本次刻意不碰）**：

- `.opencode/skills/**` —— 技能库**字节级零改动**（由新增的 `skills` 检查自证）
- `.opencode/agents/**` —— 12 个专家定义集**零改动**（`experts` 检查自证 12/12）
- 技能计数口径（仍 24 = 19 + 5）与 `V4-R2-1` 允许清单
- `openspec/config.yaml`、`openspec/specs/**`（**未改规约集 ⇒ 不触发 G2 drift**）

**风险**：

1. **新增 `python3` 依赖** —— 只用标准库、零安装；README 如实登记为**可选**；纪律只要求"能写成脚本的必须写成脚本"，不要求脚本必须跑。
2. **`invariants.json` 退化为第二定义点** —— 已用 `_note` + 文档双处声明其非权威地位。
3. **canary 短语随措辞演进过期** —— 工具报告**变体**而非布尔值，过期可见；与遗留 L-18（判据精度专项）同源，已登记进 `notes.md` 遗留。
4. **轻量路径偏离** —— 本变更属"规则变更类 change"（改了 `AGENTS.md`/`WORKFLOW.md`），按规则应走 Phase 0–5；本次显式绕过门禁，无可复算门禁记录。已在 `notes.md` 声明。

## Alternative Approaches Considered

| 方案 | 结论 | 理由 |
|------|------|------|
| 照抄 ponytail 的 `check-rule-copies.js` | **否** | 它是 Node 且耦合其 7 个宿主适配层；本项目 README 已把 Node 标为**可选**，引入 Node 依赖与之冲突。改为 Python 标准库独立实现 |
| 引入 ponytail 的编码纪律本体（懒惰阶梯 / lite-full-ultra 档位 / 平台原生查找表） | **否** | 那是**编码资产**（属 `tdd`/`implement` 技能与目标项目），非工作流资产；且强度档位按本项目标准属 Speculative Generality |
| 引入其 hooks / 多宿主适配层 | **否** | 其 always-on hook 注入**在 ZCode 上本身是坏的**（上游 issue #798，v4.10.0 代码中确认无 ZCode 分支） |
| 构建 CI | **否（本轮）** | 本轮只做"可复跑"；`all` 已支持退出码非 0，为将来接 CI 留口 |
| 顺带做机制③（把"反例演练"从允许项升为必填项） | **否** | 要改 5 份规约集 ⇒ 属改被审产物集，代价与其他项不同，用户本轮未选 |
| 顺带做 Validation Matrix 的 R↔V 差集校验 | **否** | 工具**后续可扩展**的检查项，本轮不做以避免范围蔓延 |
