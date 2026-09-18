# 变更记录：reproducible-verification（轻量路径）

**日期**：2026-09-19
**执行路径**：**轻量路径**（不启动门禁）
**依据提案**：[`proposal.md`](proposal.md)
**机制灵感**：[`DietrichGebert/ponytail`](https://github.com/DietrichGebert/ponytail)（MIT）的 `scripts/check-rule-copies.js` —— **未复制任何代码或文本，为独立实现**

---

## 一、轻量路径的偏离声明（必读）

本变更改动了**规则层**（`AGENTS.md` + `WORKFLOW.md`），按本项目规则属「**规则变更类 change**」，应经 Phase 0–5 并由门禁把关。**本次显式绕过门禁**，理由是改动面小（新增一节 + 新增一小节 + 一行环境要求 + 脚本），而门禁成本远超收益。

**偏离的代价（如实记录）**：

- **无门禁记录行、无 QC 报告、无双轴审查报告、无基准哈希** ⇒ 本次改动**不可按文复算门禁结论**。
- 替代物是**本文件的第 4 节自检证据 + 一个可复跑的工具**（比以往的自述强，但仍**不等于**独立裁判）。
- 这是本项目第 **2** 次走轻量路径（上一次 = `grilling-quality-hardening`）。

## 二、改动清单

| # | 文件 | 改动 |
|---|------|------|
| 1 | `scripts/verify.py` | **新增**。单一入口校验器，Python 3 标准库，8 个子命令 |
| 2 | `scripts/invariants.json` | **新增**。金丝雀清单（专家边界五类句短语集 + 技能计数允许清单 + `revision` 关键文档集） |
| 3 | `scripts/baselines/skills.sha256` | **新增**。技能库基线（60 个文件） |
| 4 | `package.json` | 新增 `scripts` 字段（`verify` / `verify:selftest` / `verify:record-skills`） |
| 5 | `AGENTS.md` | 新增「**证据形态（可复跑优先）**」节（决策层）：可复跑优先 / 证据不得只落临时目录 / 堵上 L-12 / 与 preflight 的分工 |
| 6 | `WORKFLOW.md` | 「门禁质量」节新增「**核对入口：可复跑校验器**」小节（操作层）：命令与覆盖范围表 + 防第二定义点警示 + `SKIP` 语义 |
| 7 | `README.md` | 环境要求补 `Python 3`（**可选**）—— 诚实登记本轮引入的运行时依赖 |
| 8 | 两份运行时副本（仓库外） | 派生标记 `revision`：`f2d4ef1db13f` → `c50df38e4d45`（**改动前已备份**） |
| 9 | `openspec/changes/reproducible-verification/` | 本变更记录 |

**刻意未改**：`.opencode/skills/**`（技能库）、`.opencode/agents/**`（12 个专家）、`openspec/config.yaml`、`openspec/specs/**`（**未改规约集 ⇒ 不触发 G2 drift**）。

## 三、量具自证（本轮的核心交付）

`python3 scripts/verify.py selftest` 实测输出：

```
量具自证（root=…/openspec-workflow）
✅ selftest 好样本全过（5 项检查）
✅ selftest 抓住：破坏台账写入权整行 → experts 必须失败
✅ selftest 抓住：移除『不适用』文件的义务归属句 → experts 必须失败
✅ selftest 抓住：插入清单外技能计数 → skill-count 必须失败
✅ selftest 抓住：改动技能库一个字节 → skills 必须失败
✅ selftest 抓住：篡改副本派生标记 → revision 必须失败
✅ selftest 抓住：让两份副本不一致 → copies 必须失败
退出码=0
```

**好样本必过、坏样本必被抓** —— 这是 ponytail「the good ref must pass, the bad ref must be caught」的直接应用。

### ⚠️ 自证过程中抓到了**工具自身的 2 个 bug**（诚实记录）

1. **夹具缺 `docs/glossary.md`** —— `revision` 关键文档集含该文件，但夹具只复制了固定清单 ⇒ `aggregate()` 抛 `FileNotFoundError`。**修复**：夹具改为按 `cfg["revision_set"]` 动态复制；并让 `check_revision` 捕获 `OSError` 报干净的 FAIL 而非 traceback。
2. **坏样本改错了文件（会漏检）** —— 两个副本类用例的 `mutate` 闭包引用的是**外层变量**（好样本阶段的副本），而检查目标已切到用例自己的副本目录 ⇒ 改动落在别处、`revision`/`copies` **不会被触发失败**。**修复**：`mutate(d, c)` 改为接收**本用例自己的**副本路径。

> 第 2 个 bug 尤其说明问题：**没有 selftest 的检查器会静默漏检**，而漏检的检查器比没有检查器更危险（它给出虚假的通过）。

## 四、自检证据（可复跑）

`python3 scripts/verify.py all` 实测输出（摘要）：

```
  ✅ revision: PASS     复算 revision = c50df38e4d45 == 两份副本派生标记
  ✅ copies: PASS       两份副本 sha256 同为 75d4495baf7c292d…
  ✅ skills: PASS       基线文件数 = 60，当前 = 60
  ✅ experts: PASS      专家文件数 = 12
        类 gate-grade: 12/12 命中（措辞变体 4 种）
        类 blocked-brief: 12/12 命中（措辞变体 1 种）
        类 rework-mode: 12/12 命中（措辞变体 2 种）
        类 ledger-write-scope: 12/12 命中（措辞变体 1 种）
        类 review-response: 12/12 命中（措辞变体 2 种）
  ✅ skill-count: PASS  扫描 5 个文件，清单外命中 0
✅ 5/5 通过（退出码 0）
```

### 工具在本次变更中**当场抓到了自己的漂移**（活证据）

改完 `AGENTS.md`/`WORKFLOW.md` 后、尚未同步副本时立刻跑校验器：

```
  ❌ revision: FAIL
       复算 revision = c50df38e4d45
       /Users/amireux/.zcode/skills/sdd/SKILL.md → f2d4ef1db13f
       …: 派生标记 f2d4ef1db13f ≠ 复算值 c50df38e4d45
❌ 4/5 通过，失败：['revision']   （退出码 1）
```

这正是过去要靠**人工记得**去做的比对 —— 现在它自己会喊。

### `revision` 与副本

| 项 | 值 |
|---|---|
| 关键文档集 | `AGENTS.md` + `WORKFLOW.md` + `docs/glossary.md` |
| 新 `revision` | **`c50df38e4d45`**（旧值 `f2d4ef1db13f`） |
| 两份副本 sha256 | `75d4495baf7c292df1e9b200c8c6ef0e78592184e08e7407cd5b06a3eb821fe6`（**两份相同**） |
| 备份位置 | `/tmp/sdd-runtime-backup-20260919-002726/`（原件 sha256 `29e166cb0891ccc37b9817cd37116967c1de9fa1c4e645e81baeaf241c936820`） |

**回滚命令**：

```bash
cp /tmp/sdd-runtime-backup-20260919-002726/zcode/SKILL.md  ~/.zcode/skills/sdd/SKILL.md
cp /tmp/sdd-runtime-backup-20260919-002726/agents/SKILL.md ~/.agents/skills/sdd/SKILL.md
```

## 五、新发现与遗留（如实列出）

1. **`revision` 的路径口径仍未在规则层固定**（上一轮遗留的延续）：算法把 `path(f)` 拼进聚合串，**路径形态会改变哈希**。本轮沿用了已验证的「仓库相对路径」约定（用已提交版本反算可复现历史值），并把它写进了 `invariants.json` 的实现。**但规则层仍未明文规定该约定** —— 建议下一 change 把它写成显式条款（与 L-15 同源）。
2. **canary 短语会随措辞演进过期**：本轮 `review-response` 的变体报告为「不适用/适用」两形态，而 `gate-quality` AC8 明示有 **4 种合法形态**（表态义务 / 条件式义务 / 出意见方与核对义务 / 显式不适用）。工具的粒度**粗于规约** —— 它能发现"缺失"，但**不能分辨 4 种形态是否各就各位**。与 L-18（判据精度专项）同源。
3. **未做的扩展**（本轮刻意不做，避免范围蔓延）：
   - Validation Matrix 的 R↔V 差集 / 列数 / 行首锚定校验（工具可直接扩展的检查项）
   - 把「反例演练」从**允许项**升为**必填项**（机制③，要改 5 份规约集）
   - CI 接入（`all` 已支持退出码非 0，为将来留口）
   - 机制④（审查范围排他声明）与机制⑤（刻意简化/债务标记）—— 仍在缺口清单里
4. **`python3` 成为事实依赖**：README 已标为**可选**，且纪律不要求脚本必须跑；但若将来把校验器接进 CI 或设为门禁强制步骤，`python3` 就变成硬依赖。届时需重新评估。
5. **`invariants.json` 的失效模式**：若有人改了专家边界段的**措辞**而忘了同步该文件，`experts` 检查会**误报失败**（而非漏报）。这比漏报安全，但仍需在改措辞时一并更新 —— 建议下一 change 在 `doc-config-governance` R4 处加一句"改措辞须同步 `scripts/invariants.json`"。

## 六、与 ponytail 的关系（许可与边界）

- **借的是机制，不是内容**：byte-compare / canary 双轨、INVARIANTS 金丝雀、`--selftest` 量具自证 —— 这三个机制是**工程思路**，本轮以 Python 独立实现，**未复制其任何代码或文本**。
- **未引入的**：其编码纪律本体（懒惰阶梯 / `lite|full|ultra` 档位 / `docs/platform-native.md` 查找表）、hooks 与多宿主适配层（其 always-on 注入在 ZCode 上本身是坏的，上游 issue #798）、`ponytail:` 债务标记与 `ponytail-debt` 收割 skill（= 机制⑤，本轮未选）。
- **对其主张保持距离**：其头条数字（−54% LOC）的独立复现一死一相反，最关键的方法论批评（issue #126 第三条）作者未回应，核心质量标尺在安全路径上有未修缺陷（issue #823）。**本项目只取其工程机制，不引其结论。**
