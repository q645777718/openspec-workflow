# OpenSpec Workflow — 专家配对版多 Agent Pipeline

**Spec-Driven Development (SDD) + Matt Pocock 工程技能 + agency-agents-zh 专家角色** —— 融合规约驱动开发、代码质量工程实践与精选专家人设的多 Agent 工作流模板。

本项目是一个 **OpenCode / ZCode / Cursor 多运行时 Agent 工作流模板**：流程骨架来自 OpenSpec，方法论来自 Matt Pocock 工程技能，各阶段角色由 [agency-agents-zh](https://github.com/jnMetaCode/agency-agents-zh) 精选专家担任（每个专家文件末尾附**职责边界硬约束**）。

**专家回答「我是谁」，skill 回答「我怎么干活」—— 两层互补。**

---

## 最近变更

### 2026-11-30 · 最终工程收敛：缺陷修复与强制接线

在现有模块内做 fail-closed 修复（未扩充架构）：

- 审计证据：`workflow_ctl verify` 增加 run.json 五态与必需文件/哈希链校验，**空证据/不存在目录不再通过**；
- 默认能力：`scripts/wf/capabilities.py` 统一解析，缺配置不得关闭强制能力；`new_change` 默认写入 current profile；
- 成本治理：价格表 + 显式上限估算，Token/金额双预算，幂等 keyset，超限 `verify` 失败；
- 复用校验：去注释/字符串后按调用/构造/继承/注入/类型引用判定；查询证据由执行层记录；
- 审批边界：nonce + decision/run/input/gate 哈希绑定，重放/跨 run 拒绝；同机剩余风险如实登记；
- 强制隔离：显式或任务声明不得弱化 Phase 4 `FRESH_CONTEXT`。

验收状态（详见 `openspec/changes/workflow-final-hardening-and-acceptance/acceptance-matrix.md`）：
FH01—FH06/FH08 PASS；FH07 本机 PASS（agent-mediated L2 已拒；其他宿主 NOT_EVALUATED）；FH09/FH10/FH11 与 A01—A12 原文 **NOT_EVALUATED**（缺真实用户/CodeGraph/多宿主/原文）。全量 460 测试：454 通过、5 跳过、1 个环境失败（基线同失败）。

### 2026-11-24 · 入口接线：flow_gate / targetctl / 多任务 E2E

扩展能力不再只是独立脚本：

- `/sdd` 与 `/workflow-conductor` 每阶段强制调用 `scripts/flow_gate.py start/phase`；
  Phase 3 按 `dispatch → task-done → merge`；Phase 4/5 用 `done/archived`；
- 目标业务仓用 `scripts/targetctl.py init/check/upgrade/uninstall`（manifest + 本地修改/冲突检测）；
- `scripts/new_change.py` 生成 change 脚手架；风险信号默认“未知”，必须先评估；
- `scripts/e2e_flow_demo.py` 在临时目标仓跑通轻量 + 两任务隔离 + 汇合；
- 新 holdout 模型盲测仍为 `NOT EVALUATED`（无独立模型运行）；单/多 Agent 已跑 3 组小任务探索性对照
  （multi 更慢、token 约 2.5 倍，无质量收益）；运行时副本已窄同步。

入口说明：[`docs/ext/flow-entry.md`](docs/ext/flow-entry.md)；验收报告：
[`docs/testing/acceptance-report-flow-integration.md`](docs/testing/acceptance-report-flow-integration.md)。

### 2026-11-24 · 扩展层：风险档位 / 规则包 / 多 Agent 任务图 / CI

在**不改核心状态机**的前提下新增四个可复跑扩展（workpad、reconcile、门禁分级、哈希/drift 不变）：

- **风险档位**：`light / standard / high`，按硬/软信号与证据判定，轻量不跳门禁；
  `scripts/risk_profile.py check --change-dir <dir> --stage plan|done`
- **阶段化规则包**：core + Phase 0–5 按需加载，完整性/重复定义/核心不变量/体积下降机械核对；
  实测 core+Phase 包相对全量基线减少 **38%–65%**（近似 token 法，非精确 tokenizer）；
  `scripts/rules_pack.py verify | compose --phase N | measure`
- **多 Agent 任务图**：DAG、写集冲突、三种协作模式、隔离 worktree、任务级双评审、handoff；
  `scripts/task_graph.py validate|next|handoff` + `scripts/worktree_iso.sh`
- **安装诊断与 CI**：`scripts/doctor.py`、`scripts/ci_check.py`、
  [`.github/workflows/openspec-verify.yml`](.github/workflows/openspec-verify.yml)；
  NOT EVALUATED 不转 PASS。

入口与边界：[`docs/ext/README.md`](docs/ext/README.md)。
自检：`python3 scripts/ext_selftest.py`、`python3 -m unittest tests.test_workflow_ext -v`、
`python3 scripts/ci_check.py --config .openspec-ci.json`（无活动 change ⇒ 退出 2 属预期）。

### 2026-11-24 · 校验汇总三态（NOT EVALUATED）

`verify.py all` 的汇总改为**分组三态**：空组或全 SKIP 不再打印「业务门禁通过」，而是 `NOT EVALUATED` 且退出 **2**；有活动 change 且全过仍退出 0，任一失败退出 1。

- 自检：`python3 scripts/verify.py all`（无活动 change ⇒ 退出 2 属预期）
- 规约：[`verify-honesty`](openspec/specs/verify-honesty/spec.md) / [`verify-json-summary`](openspec/specs/verify-json-summary/spec.md)

### 2026-11-23～24 · A–D 量具 + Change E 订单导出狗粮

A–D 四能力已归档：需求歧义映射、选型证据顺序、实现交接三动作、拓扑故障推导。Change E 把 `docs/examples/order-export` 升级为可运行 change：19 个 unittest、定向变异、四判据实际生效。

- 新增子命令：`ambiguity-scan` / `selection-order` / `fault-derivation` / `implement-trace`
- 狗粮归档：[`openspec/changes/archive/2026-11-24-order-export-dogfood/`](openspec/changes/archive/2026-11-24-order-export-dogfood/)
- 自检：`python3 scripts/verify.py all`（归档后活动扫描为 0，历史证据见上方归档）

### 2026-11-16 · `constituent-depth-exploration-loop`（业务落地主路径）

强制 **业务结果↔机制↔验收** 映射 + 默认两候选 + 条件架构探深；`verify.py business-landing`；与构成深度表正交（禁止冒充）。

- 归档：[`openspec/changes/archive/2026-11-16-constituent-depth-exploration-loop/`](openspec/changes/archive/2026-11-16-constituent-depth-exploration-loop/)
- 自检：`python3 scripts/verify.py business-landing`

### 2026-11-16 · `marketing-system-dogfood`

本仓狗粮：假装营销活动走通构成深度表 + `verify.py constituent-depth` 种红；**不**同步共享规约、**不**写根 CONTEXT 营销词。

- 归档：[`openspec/changes/archive/2026-11-16-marketing-system-dogfood/`](openspec/changes/archive/2026-11-16-marketing-system-dogfood/)

### 2026-11-16 · `implementation-depth-adjudication`

构成深度裁决：Phase 1 强制 `constituent-depth.md`（或合法整表 N/A）；`deep`↔VM/DoD；`shallow` 须 `upgrade:`；G2/G3 经 `verify.py constituent-depth`；与 `DEEPENING` 正交。

- 归档：[`openspec/changes/archive/2026-11-16-implementation-depth-adjudication/`](openspec/changes/archive/2026-11-16-implementation-depth-adjudication/)
- 自检：`python3 scripts/verify.py constituent-depth`

### 2026-11-16 · `human-readable-spec-layer`

人读层：change 根 `human-brief.md` + proposal/design/tasks 扫读节；G2 **形状 fatal**（`verify.py human-brief`），文笔仅 advisory；不新增斜杠技能。

- 归档：[`openspec/changes/archive/2026-11-16-human-readable-spec-layer/`](openspec/changes/archive/2026-11-16-human-readable-spec-layer/)

### 2026-11-16 · 固定斜杠挂载（gstack 式）+ 业务闭环 / 跨能力探测

拉仓到 Cursor / ZCode 后**必须**安装固定斜杠（禁止只拷规则集）：

```bash
./scripts/install-agent-runtime.sh
python3 scripts/verify.py pinned-skills
```

必暴露：`/sdd` · `/workflow-conductor` · `/cross-capability-probe` · `/business-closed-loop-check`  
清单：[runtime-skills/PINNED.md](runtime-skills/PINNED.md)

同日落地并归档：

- **业务闭环检测**：Phase 3 hop 证据表（WIRED/BROKEN）+ `verify.py closed-loop`  
  归档：[2026-11-16-business-closed-loop-check](openspec/changes/archive/2026-11-16-business-closed-loop-check/)
- **跨能力交互探测**：Phase 0 WHEN→THEN 成文 + `delivery-chain` 形状核对  
  归档：[2026-11-16-cross-capability-interaction-probe](openspec/changes/archive/2026-11-16-cross-capability-interaction-probe/)

技能口径见 [`AGENTS.md` §技能清单](AGENTS.md)（流水线 **33** = 24+5+4；`/sdd` 为运行时前台，不计入该口径）。

### 2026-11-12 · `test-quality-depth-ladder` + `acceptance-coverage-anti-lazy`

两刀正交、均已归档并同步 Cursor / ZCode：

**层 A · 边界类深度地板**（`test-quality` 7→10）

- 增补 **清洁上下文** / **耦合链路** / **量级阶梯**，堵住窗口污染假绿、单侧 mock 假绿、小 N 冒充容量
- 词汇表、验收样本模板、`verify.py test-quality`（`TQ_CLASS_COUNT=10`）已对齐
- 归档：[`openspec/changes/archive/2026-11-12-test-quality-depth-ladder/`](openspec/changes/archive/2026-11-12-test-quality-depth-ladder/)

**层 B · 验收完备度反偷懒**（新 capability `acceptance-coverage-completeness`）

- 等价类/组合清单先行 + 样本映射；自建专家 `testing-acceptance-adversary`（Maker≠Checker）
- Phase 2 增列四项 fatal（清单映射 / 攻击清单与角色分离 / 对抗关闭 / 活库勾选）；密度对照为 **advisory**
- **不**采用「一律 ≥100 条」KPI；`python3 scripts/verify.py acceptance-coverage`
- 归档：[`openspec/changes/archive/2026-11-12-acceptance-coverage-anti-lazy/`](openspec/changes/archive/2026-11-12-acceptance-coverage-anti-lazy/)
- 派生 revision=`e067b4839a01`；专家 **17**（含验收对抗者）

### 2026-11-05 · `command-style-dynamic-dispatch`

- 规则层引入 **Command 式动态派发**（借鉴 LangGraph `Command` 语义，**不**引入图运行时）
- 配置清单 `dispatch_table` + 台账「下一跳 Command」+ `python3 scripts/verify.py dispatch`
- 旧「按需」支援触发表并入派发表；阶段主责路由与 WIP=1 / 串行派发不变
- ADR-0005；词汇表新增相关机制术语

## 本文件的权威范围与判定规则（上手引导）

**本文件的权威范围 = 怎么上手**：环境要求、安装、跑一次变更的最短路径、目录结构。

**判定规则**：问题答案若为"新用户怎么开始" ⇒ 归本文件；若为"应该由谁做 / 是否阻断" ⇒ 归规则文档 [`AGENTS.md`](AGENTS.md)；若为"按什么步骤做 / 超时多少" ⇒ 归执行文档 [`WORKFLOW.md`](WORKFLOW.md)。

**同一事实只有一个权威落点**：本文件**只允许链接**流程细节 —— 不复制阶段描述、阶段执行步骤、专家与技能清单、路由表、四条铁律与门禁分级（均为 [`AGENTS.md`](AGENTS.md) / [`WORKFLOW.md`](WORKFLOW.md) 的权威范围）。

**先读哪一份**：

| 你想知道 | 读哪份 |
|---------|--------|
| 谁做什么、路由到哪个专家、专家与技能清单、门禁分级 | [`AGENTS.md`](AGENTS.md) |
| 每个阶段的具体步骤、产物、出口条件、超时预算 | [`WORKFLOW.md`](WORKFLOW.md) |
| 机制术语（workpad / reconcile / drift / blocked / attempt / gate 分级 / Validation Matrix / DoD …） | [`docs/glossary.md`](docs/glossary.md) |
| 难回退决策的"为什么" | [`docs/adr/`](docs/adr/) |
| 一次完整变更长什么样（提案 → 设计 → 质检 → 三轴审查 → 归档的真实实例） | [`openspec/changes/archive/`](openspec/changes/archive/) |

---

## 环境要求

- **OpenCode**（Agent 运行环境）
- **Git**（版本管理）
- **Node.js**（**可选**）>= 18 —— 仅在改用下方"在线安装技能"这一替代路径时才需要。技能与专家**已内置于本仓库**，正常使用不需要 Node
- **Python 3**（**可选**）—— 用于仓库内校验器 `scripts/verify.py`（**仅标准库**，无需安装任何包）。跑 `python3 scripts/verify.py all` 即可复跑判据证据；不跑它也不影响流程

## 安装

### 1. 克隆项目

```bash
git clone https://gitee.com/October123123/openspec-workflow.git
cd openspec-workflow
```

### 2. 技能（已内置）+ 固定斜杠挂载（必做）

上游 Matt Pocock 方法论技能（中文版）已内置于 `.opencode/skills/`。**数量口径与内嵌清单见 [`AGENTS.md` §技能清单](AGENTS.md)**（含上游快照标识与技能库同步记录的位置）。

**像 gstack 一样**：拉仓到 Cursor / ZCode 后，必须跑安装脚本，才能在 Agent 输入 `/` 时稳定看到固定斜杠：

```bash
./scripts/install-agent-runtime.sh          # 默认挂 Cursor + ZCode
# 或：./scripts/install-agent-runtime.sh --host cursor
python3 scripts/verify.py pinned-skills     # 源文件 + 挂载点自检
```

固定斜杠（必暴露）：`/sdd` · `/workflow-conductor` · `/cross-capability-probe` · `/business-closed-loop-check`  
清单见 [`runtime-skills/PINNED.md`](runtime-skills/PINNED.md)。

如改用在线安装上游技能，与内置**二选一**（双装会导致每个技能装两遍）：

```bash
npx skills@latest add vinvcn/mattpocock-skills-zh-CN
```

### 3. 专家 Agent（已随本项目提供）

精选专家已在 `.opencode/agents/`，在 OpenCode 中通过 `@slug` 调用（如 `@engineering-code-reviewer`）。**数量口径与清单见 [`AGENTS.md` §专家清单](AGENTS.md)**。

如需重新生成或更新：

```bash
git clone https://github.com/jnMetaCode/agency-agents-zh.git
cd agency-agents-zh
./scripts/convert.sh --tool opencode
# 按需挑选 output/opencode/agents/*.md 复制到本项目 .opencode/agents/
# ⚠️ 只保留 AGENTS.md 专家清单中列出的专家 —— 全量安装上游专家库会稀释 Agent 匹配命中率
```

### 4. 初始化配置

在 OpenCode 中运行一次：

```
/setup-matt-pocock-skills
```

这将配置 Issue Tracker（GitHub Issues）和 triage labels。

### 交付模型（重要）

**用户只与一个主 Agent 交付。** 全部专家均为 `mode: subagent`，不进入主 Agent 选择器，由主 Agent 按路由表调度，所有产物回流主 Agent 统一汇总。权威表述见 [`AGENTS.md` 铁律 4 与「单一对外入口」](AGENTS.md)。

### 两个入口

本仓库的规则集（`AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md`）是**唯一权威源**；运行时有两种进入方式：

1. **直接用 OpenCode** —— 主 Agent + `@slug` 专家 + `opsx-*` 命令（见下方最短路径）。
2. **经 ZCode 侧的 `/sdd` 运行时入口**（可选）—— 该入口是规则集的**派生副本**，只承载调度协议；权威源仍是本仓库，副本头部带派生标记（规则集路径 + `revision`）用于自检是否落后。派生关系与同步纪律见 [`AGENTS.md` §运行时副本是派生副本](AGENTS.md)。

> **ZCode 侧还需一份规则集副本**用于解析专家人设、模板与 `verify.py`（推荐落在 `~/.zcode/openspec-workflow/`）。各 skill 内对该路径的引用应指向 ZCode 自身副本，**不要指向 Cursor 安装路径**，避免形成跨运行时隐式依赖。

---

## 架构工作硬化（2026-10-19）

在既有六阶段 + 交付 harness 之上，新增“架构是否选对、是否被验证、是否被独立审查”的机械控制面：

- **候选方案与决策因素**：design 模板强制至少两个候选 + 驱动因素 + 可逆性 + 否决理由 + 改选触发。
- **QAS → fitness function**：每条高优先级质量属性必须映射到可执行检查（命令/测试/指标/断言），`N/A` 必须带理由。
- **W0 走通骨架**：跨 seam / 新基础设施 / 跨进程契约的 change，W0 的 `DoD 层` 必须是 **L3**；L1/L2 会被 `guard` 拒绝。
- **ADR 生命周期**：`docs/adr/INDEX.md` + `0000-template.md`；架构关键 ADR 必须有 Options / Decision Factors / Consequences / Revisit Triggers。
- **Architecture & Risk 第三轴**：Phase 4 三轴（Standards / Spec / Architecture & Risk）；第三轴首轮 advisory，报告必须声明隔离状态。
- **阶段上下文清单**：`templates/context-manifest.yaml` 声明每阶段必读/禁读/可写/预算；`guard` 检查其存在。
- **G3/G4 可复算**：配置未声明 `paths` 时，校验器解析契约的「落地文件集」复算实现产物集。
- **L3 证据**：真实跨进程 harness 示例（gateway→alert→agent，trace chain、并发、负样本、metrics）见目标仓 `ai-timeseries-platform` 的归档 change `tenant-quota-l3`。

---

## 交付链硬化（2026-10-22）

在六阶段 + 架构控制面之上，把「需求拆解 → 契约左移 → 测试一体化 → 联调诊断 → 发布校验」补成一条**可机械核对的端到端交付链**。**不新增编排 Phase，不引入外部 runtime。**

- **Phase 0 需求拆解流水线**：`product-manager` 须读取需求源（多模输入 A/B/C）+ 项目知识库，产出独立「需求拆解文档」（业务点 / **跨能力业务交互**或合法无联动声明 / 接口清单 / 业务约束 / 风险点）；无成文不得进 Phase 1。交互探测见技能 `cross-capability-probe` 与 2026-11-16 最近变更。
- **Phase 1 契约条件强制**：跨 FE·BE / HTTP·MQ / 事件 ⇒ design 必须含接口契约；触及持久化模型 ⇒ 必须含 DDL/迁移草案。单模块无跨端可 `N/A` + 理由，G2 对适用项缺失判 `fatal`。
- **Phase 3 测试一体化**：实现票完成后派发 `testing-integration`，生成并执行 L2/L3（适用时 UI）用例、出测试报告与缺陷清单、识别联调阻塞点；**不得自填 `verified` / 自称 G3 `pass`**（L1 主路径仍归实现者 TDD）。
- **Phase 3 联调回修环**：L2/L3 失败派发 `integration-diagnosis`，workpad 须记诊断摘要（契约 / 后端 / 前端 / 环境）与迭代计数；默认最大迭代 **3** 次，达上限 ⇒ `blocked` 或人工 `ACCEPT_WITH_RISKS`，**禁止无限空转或静默标绿**。
- **Phase 3 可选发布校验票**：仅当 change/拆解/契约**显式声明**需要上线或发版时，由 `release-verification` 执行静态检查摘要 / 变更风险评估 / 发版前清单 / 冒烟；未声明则 `N/A`。
- **机械门禁**：`verify.py delivery-chain` 核对需求拆解模板、契约条件强制、联调槽、三位新专家与清单计数。

专家数量曾由 **13 → 16**（三位交付链专家均为本仓库自建）；**2026-11-12** 再增 `testing-acceptance-adversary` ⇒ 现为 **17**。完整清单与触发条件见 [`AGENTS.md` §专家清单](AGENTS.md)。

> 阶段级细则（执行步骤 / 产物 / 出口条件 / 超时预算）以 [`WORKFLOW.md`](WORKFLOW.md) 的 Phase 0 / Phase 1 / Phase 3 为准；本段只作增量速览。

---

## 跑一次变更的最短路径

```bash
/grill-with-docs "我想要实现..."      # Phase 0 需求对齐 + 需求拆解（@product-manager）
/cross-capability-probe             # Phase 0 跨能力 WHEN→THEN（可单独补跑）
opsx-propose "my-change"            # Phase 1 设计与规约（@engineering-software-architect）
# 人读审阅（推荐）：先打开 openspec/changes/<name>/human-brief.md，再扫 proposal/design/tasks 开头「扫读摘要」
python3 scripts/verify.py human-brief   # G2 形状：五节非空 + 模板扫读节
# Phase 2 方案质检（@project-manager-senior，只审不修；含 human-brief 形状 fatal）
opsx-apply "my-change"              # Phase 3 实现（@engineering-frontend-developer / @engineering-backend-architect）
#   ├─ 测试一体化（@testing-integration：L2/L3，不自填 verified）
#   ├─ /business-closed-loop-check  # 跨 seam 闭环 hop 取证（可单独跑）
#   ├─ 联调失败 → @integration-diagnosis 回流（默认 ≤3 轮）
#   └─ 声明发版 → @release-verification（否则 N/A）
/code-review                        # Phase 4 三轴审查（@engineering-code-reviewer，只审不修）
opsx-archive "my-change"            # Phase 5 归档与规约同步（@engineering-technical-writer）
```

人读层示例见 [`openspec/changes/audit-pass-inbox-notify/human-brief.md`](openspec/changes/audit-pass-inbox-notify/human-brief.md)。  
每步的具体步骤、产物与出口条件见 [`WORKFLOW.md`](WORKFLOW.md)；路由判定见 [`AGENTS.md` §Routing Rules](AGENTS.md)。

**独立流程（按需）**：

```bash
/improve-codebase-architecture      # 架构体检（定期）
# Bug 诊断：@testing-reality-checker 只诊断，修复回流实现阶段
```

细节见 [`WORKFLOW.md` §独立流程](WORKFLOW.md)。

---

## 质量与完成判定（本文件只链接，不复制定义）

本流水线对「交付是否可信」有多层**可机械核对**的要求，其**定义不在本文件**：

- **极端场景测试**（`test-quality`）：边界类覆盖（R↔E 差集为空）+ 可证伪证据；清单固定 **10** 类（含清洁上下文 / 耦合链路 / 量级阶梯）。规约见 [`openspec/specs/test-quality/spec.md`](openspec/specs/test-quality/spec.md)。
- **验收完备度反偷懒**（`acceptance-coverage-completeness`）：等价类清单先行 + 对抗攻击关闭 + 活库勾选（fatal）；样本密度对照（advisory）。与 `test-quality` 正交（类目深度 vs 完备度流程）。规约见 [`openspec/specs/acceptance-coverage-completeness/spec.md`](openspec/specs/acceptance-coverage-completeness/spec.md)。
- **完成判定**（`completion-verification`）：门禁结论 `pass` 须同时满足**五门合取**（证据 / 独立 / 自洽 / 完整 / 对齐）；台账「门禁记录行」带**独立验证位列 `verified`**（`pass` 且 `verified != true` ⇒ 门禁不成立）；被审产物集的删除/改名未申报 ⇒ 判 `drift`。规约见 [`openspec/specs/completion-verification/spec.md`](openspec/specs/completion-verification/spec.md)，分级判定见 [`AGENTS.md` §门禁分级](AGENTS.md)。
- 共享规约总览：[`openspec/specs/INDEX.md`](openspec/specs/INDEX.md)。

一句话：**「完成」= 在当前判据与 oracle 下不可证伪的完成**，不是绝对真理；报告须含 `limitations` 段登记未解决的未知。

---

## 能力补全模板

澄清 / 假设 / 未决问题 / 选型矩阵 / 架构 / 测试策略 / 覆盖矩阵 / Java 标准与审查清单见 `templates/`（及仓库根 `standards/`、`review-checklist-java.md`）。  
填满样例（订单导出）：[`docs/examples/order-export/README.md`](docs/examples/order-export/README.md)。

校验子命令：`clarify` / `assumptions` / `selection` / `coverage` / `standards` / `presence`（已接线命令表与 `BUSINESS_SEGMENT`）。  
`presence` 按变更清单 status 要求 clarify/assumptions/selection/coverage；缺文件 FAIL；N/A 须显式理由。  
**分级 fatal**（依据 `capability-completeness`）：Phase 0 clarify/assumptions、Phase 2 selection、Phase 3 coverage、Phase 4 standards（标准文件双缺仍 SKIP）、以及 `presence`。规约见 [`openspec/specs/capability-completeness/spec.md`](openspec/specs/capability-completeness/spec.md)。

## 校验器命令

```bash
python3 scripts/verify.py all                  # 全部门禁；0=两组 pass，1=任一 FAIL，2=至少一组 NOT EVALUATED
python3 scripts/verify.py delivery-chain       # 需求拆解模板（含跨能力交互节）/ 活动拆解形状 / 契约条件强制 / 联调槽 / 新专家 / 清单计数
python3 scripts/verify.py closed-loop          # 业务闭环 hop 证据表形状（WIRED/BROKEN；未处理 BROKEN ⇒ FAIL）
python3 scripts/verify.py pinned-skills        # 固定斜杠 /sdd 等源文件 + 挂载点
python3 scripts/verify.py architecture         # 候选方案 / QAS 可执行检查 / W0 / ADR 扩展字段
python3 scripts/verify.py guard                # WIP=1 / 契约字段 / W0 L3 / context manifest
python3 scripts/verify.py metrics              # 台账派生聚合：耗时 / attempt / 门禁失败 / findings
python3 scripts/verify.py dispatch             # Command 式派发：下一跳 Command 形状 + row-id∈派发表
python3 scripts/verify.py test-quality         # 边界类 10 类接线 / 词汇表 / Phase 2·3 核对项
python3 scripts/verify.py acceptance-coverage  # 完备度接线：对抗者 / 四 fatal+两 advisory / 模板 / 活库
python3 scripts/verify.py clarify              # 能力补全：覆盖网格 / 问题卡 / DoR（advisory）
python3 scripts/verify.py assumptions          # 能力补全：假设表（advisory）
python3 scripts/verify.py selection            # 能力补全：选型矩阵（advisory）
python3 scripts/verify.py coverage             # 能力补全：覆盖矩阵（advisory）
python3 scripts/verify.py standards            # 能力补全：Java 标准与审查清单（advisory）
python3 scripts/verify.py presence             # 阶段产物存在性：按变更清单 status 要求文件；缺则 FAIL；N/A 须显式理由
python3 scripts/verify.py ambiguity-scan       # 歧义扫描 / 示例映射 / 问题召回双统计（advisory）
python3 scripts/verify.py selection-order      # 选型顺序四步闸：约束→本地→外查→实验（advisory）
python3 scripts/verify.py fault-derivation     # 七信号故障推导 + 反向验证（advisory）
python3 scripts/verify.py implement-trace      # 实现票三动作：改前读路径 / 改中真实入口 / 改后可用可读（advisory）
python3 scripts/verify.py selftest             # 量具自证：好样本必过、坏样本必被抓
```

> 完整子命令见 `--help` / `WORKFLOW.md` 命令表（含 `revision` / `copies` / `skills` / `experts` / `completion` / `record-skills` 与上列能力补全五项等）。

目标项目可用 `./scripts/sdd-verify.sh guard` 调用同一校验器；规则集不可用时 fail closed。

---

## 目录结构

```
.
├── AGENTS.md                    ← 规则文档：谁做什么（路由 / 铁律 / 门禁分级 / 专家与技能清单）
├── WORKFLOW.md                  ← 执行文档：怎么做（阶段步骤 / 产物 / 出口条件 / 超时预算）
├── CONTEXT.md                   ← 领域术语表（需求对齐时填充）
├── README.md                    ← 本文件（上手引导）
├── CURSOR.md                    ← Cursor 适配说明与路径映射
├── package.json                 ← 项目元信息
├── templates/                   ← design / proposal / requirements-decomposition / qc-report / review-report / execution-contract / acceptance-samples / equivalence-inventory / acceptance-attack-list / context-manifest 模板
├── agents/                      ← Cursor 布局的专家副本（OpenCode 用 .opencode/agents/）
├── .opencode/                   ← 系统文件（勿手动编辑）
│   ├── agents/                  ← 精选专家定义（末尾附「🚧 职责边界」；含验收对抗者）
│   ├── commands/opsx-*          ← OpenSpec 命令
│   └── skills/                  ← 内嵌技能库（含 UPSTREAM.md 同步记录）
├── docs/
│   ├── glossary.md              ← 流水线机制术语的唯一定义点
│   ├── testing/                 ← 漏测探针活库示范（业务仓可复制演进）
│   ├── adr/                     ← 架构决策记录（INDEX.md + 0000-template.md）
│   └── agents/
│       ├── issue-tracker.md     ← Issue 跟踪器配置
│       └── domain.md            ← 领域文档布局规范
├── openspec/
│   ├── config.yaml              ← 配置清单（技能引用 / 门禁字段 / 契约字段）
│   ├── specs/                   ← 共享规约（归档阶段的同步目标）
│   └── changes/
│       ├── archive/             ← 已归档变更
│       └── {name}/              ← 活动变更
│           └── specs/           ← 变更局部规约
├── skills/
│   └── engineering/README.md    ← 技能参考文档
└── .superpowers/                ← 进度追踪（台账）
```

---

## License

MIT

## Cline Runtime 集成（控制面 + 执行面）

把 Cline 作为**可替换的 Agent Runtime** 接入既有流水线：Python 控制面负责门禁/状态机/DAG/
上下文/预算/审计/恢复，Node 执行面是单次、单任务、只带三个虚拟工具的 SDK worker。
workpad 仍是唯一权威状态源；候选与门禁 PASS 强制分离。

```bash
# 1) 安装并锁定 SDK（Node >= 22）
(cd runtime/cline && npm ci --ignore-scripts && npm test && npm run probe)

# 2) 环境自检（不打印密钥）
python3 scripts/workflow_ctl.py doctor --from-zcode deepseek

# 3) Phase 3：真实门禁 + 真实模型 + 隔离 worktree + 受控测试
python3 scripts/workflow_ctl.py run --target /abs/repo --change-dir /abs/repo/openspec/changes/<name> \
  --phase 3 --from-zcode deepseek --run-dir /abs/outside/run --sandbox auto
python3 scripts/workflow_ctl.py verify --run-dir /abs/outside/run

# 4) 真实业务端到端（合成“订单导出”仓，含证据落盘）
python3 scripts/cline_e2e_real.py --from-zcode deepseek --evidence-dir /abs/outside/evidence

# 5) 强隔离（Docker）：worker 与测试都在容器内，无宿主挂载
python3 scripts/cline_e2e_real.py --from-zcode deepseek \
  --sandbox docker --test-image python:3.12-slim --evidence-dir /abs/outside/evidence-docker

# 6) CodeGraph 真实查询 / 串行 vs 隔离并行 A/B / Java 业务样例
python3 scripts/cline_e2e_real.py --from-zcode deepseek --sandbox docker --codegraph \
  --evidence-dir /abs/outside/evidence-codegraph
python3 scripts/cline_ab_real.py --from-zcode deepseek --sandbox docker \
  --evidence-dir /abs/outside/evidence-ab
python3 scripts/cline_java_e2e_real.py --from-zcode deepseek --sandbox docker \
  --test-sandbox off --evidence-dir /abs/outside/evidence-java
```

- 单任务候选入口：`scripts/workflow_run.py`（退出码 0 仅表示生成候选，**不是**门禁 PASS）。
- 六阶段控制器：`scripts/workflow_ctl.py`（`status/run/resume/verify/doctor/gate`）。
- 目标仓安装：`scripts/targetctl.py init|upgrade|doctor`（只装源码与锁文件，不装 `node_modules`）。

**真实验收现状**：真实 SDK/模型/工具调用/usage/测试闭环已跑通并有仓库内证据；
**Docker 强隔离模式实测 `enforced=true`**；CodeGraph 真实查询、串行 vs 隔离并行 A/B、
Java order-service 业务 E2E、故障注入/恢复均已实跑。`sandbox-exec` 模式仍因宿主联软 DLP
拦截为 NOT EVALUATED；IoT 无真实环境。完整人类审批与独立评审未执行，因此状态为
`WAITING_INDEPENDENT_REVIEW`，**不得**宣称整套验收通过或推送。
详见 [接入说明、命令与 A01–A12 验收对照](docs/ext/cline-runtime.md)。
