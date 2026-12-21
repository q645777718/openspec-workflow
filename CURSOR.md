# Cursor 适配说明（v2.1.0 · 2026-10-10 同步）

本机 OpenSpec 专家配对工作流已从 `openspec-workflow`（zip `openspec-workflow-master`，package `2.1.0`）同步。

**2026-11-25 增量（tool-evidence-hygiene）**：工具取证卫生硬约束（够用即停 / 溯源按需 / 非 Shell 优先 / Aborted 规避）；挂入 core 规则包；不 hook Cursor Shell。权威：`AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md`。

**2026-11-16 增量（business-closed-loop-check）**：Phase 3 业务闭环 hop（WIRED/BROKEN）+ `business-closed-loop-check`；技能口径 32=24+5+3；`verify.py closed-loop`。已 rsync Cursor/ZCode；`install-agent-runtime.sh` 挂载固定斜杠；派生 revision=`07b74a6ec903`。

**2026-11-16 增量（cross-capability-interaction-probe）**：Phase 0 强制「跨能力业务交互」WHEN→THEN；自建 skill `cross-capability-probe`；`delivery-chain` 核对模板与活动拆解形状。已随上条同步。

**2026-11-12 增量（acceptance-coverage-anti-lazy）**：验收完备度反偷懒——等价类清单先行 + `testing-acceptance-adversary` + 活库勾选 fatal；密度对照 advisory；专家 17；`verify.py acceptance-coverage`；派生 revision=`e067b4839a01`。已 rsync Cursor/ZCode。

**2026-11-12 增量（test-quality-depth-ladder）**：`test-quality` 边界类 7→10（增补清洁上下文 / 耦合链路 / 量级阶梯）；词汇表与验收样本模板同步；堵住窗口污染假绿、单侧 mock 假绿、小 N 冒充容量。权威源仓库拉自 Gitee 后改规约，再 rsync 至 Cursor/ZCode。

**2026-11-05 增量（codegraph-architect-impact）**：结构影响面证据 + CodeGraph 钉版本 bootstrap（`ensure-codegraph` / 当时 pin 1.6.2；现行版本见 `scripts/codegraph.pin` / MCP 模板）+ 薄技能 `codegraph-impact`；技能口径 30=24+5+1；`~/.cursor/openspec-workflow` 与 `~/.zcode/openspec-workflow` 已全量 rsync；`~/.cursor/skills/codegraph-impact` 已挂载；派生 skill revision=`90cacb7e24be`。

**2026-11-05 增量（command-style-dynamic-dispatch）**：规则层 Command 式动态派发（`dispatch_table` / 下一跳 Command / `verify.py dispatch` / ADR-0005）；先前已 rsync；派生 skill revision 现已前进至 `90cacb7e24be`（见上条）。

**2026-11-05 增量（matt-onramp-hardening）**：架构体检后半段纪律（DEEPENING / DESIGN-IT-TWICE / ADR 闭环）；wayfinder/triage 独立流程；会话边界 phase-boundaries；handoff≠workpad；blocked→wizard；retro/pr；implement-spec 非默认约束；上游技能 19→24（总 29）；config.skills 补 prototype/wayfinder/triage/wizard/pr/retro。

**2026-10-22 增量（sdd-agent-delivery-chain）**：专家 13→16（`testing-integration` / `integration-diagnosis` / `release-verification`）；Phase0 需求拆解；Phase1 契约/DDL 条件强制；`verify.py delivery-chain`；派生 revision 见 `~/.cursor/skills/sdd/SKILL.md`。

本次相对 2026-09-20 装的增量：归档 change `edge-case-test-quality` —— 新增 capability `test-quality`（边界类 / 极端场景 / 可证伪证据），Phase 2 fatal 机械核对由 5 项扩为 7 项，Phase 3 出口 fatal 由 3 项扩为 5 项，校验器新增 `test-quality` 子命令，词汇表补三条术语。技能快照仍为 UPSTREAM `9fb0161`；`grill-with-docs` 保留 Cursor 增强版（不上游 stub 覆盖）。

**2026-10-19 增量**（自目标仓 `ai-timeseries-platform` 归档 change `harness-delivery-hardening` 回写）：Phase 3「会话规程」（WIP=1 / Pass-state / Maker≠Checker / 三层 DoD / 闭环门闩）；G3 `paths` 含 `workpad.md`；词汇表补 SDD 执行 harness 六术语；派生 skill `openspec-workflow` Hard rules 同步。

**2026-10-19 增量（sdd-architecture-hardening + 能力补全）**：Phase 0 QAS；Phase 1 候选方案/决策因素；W0 的 DoD 层必须是 L3；Phase 4 三轴（Standards / Spec / Architecture & Risk）；ADR 索引与 Revisit Triggers；context manifest；`verify.py architecture/guard/metrics`；G3/G4 从契约「落地文件集」复算；第三轴报告必须声明隔离状态。

## 路径映射

| OpenCode 原版 | Cursor 本机 |
|---------------|-------------|
| `.opencode/skills/*` | `~/.cursor/skills/*` |
| `.opencode/agents/*` | `~/.cursor/openspec-workflow/agents/*` |
| `.opencode/commands/opsx-*` | `~/.cursor/skills/opsx-*`（斜杠命令 wrapper） |
| `WORKFLOW.md` / `AGENTS.md` / `docs/` | `~/.cursor/openspec-workflow/` |
| `scripts/verify.py` | `~/.cursor/openspec-workflow/scripts/verify.py` |
| `.superpowers/` 模板 | `~/.cursor/openspec-workflow/templates/superpowers/` |

上游文档中的 `.opencode/...` 路径按上表理解；不要改写权威文档里的原路径（避免与 OpenCode 副本漂移）。

## 单一对外入口

Cursor 中没有 OpenCode 的 subagent 选择器。用户通过 **`/sdd`**（唯一主入口）与主 Agent 交付；`/workflow-conductor` 为**已废弃别名**，收到后立即转发到 `/sdd`。主 Agent 按 `AGENTS.md` 路由表加载对应 skill，并以 `~/.cursor/openspec-workflow/agents/` 中的专家人设约束行为。

## Phase 2 说明

上游将 QC 清单内嵌于 `project-manager-senior` 专家边界（不引用外部 `plan-qc` 技能名以防幻觉）。Cursor 保留 **`plan-qc`** skill 作为 Phase 2 的可执行入口（`/opsx-qc`），语义等价于该专家的「只审不修」质检，并跟进最新 fatal/advisory 机械核对项（含 `test-quality` R2/R3）。

## 固定斜杠挂载（必做 · gstack 式）

从仓库同步到本机后执行：

```bash
./scripts/install-agent-runtime.sh --host cursor   # 或 all
python3 scripts/verify.py pinned-skills
```

必暴露：`/sdd` · `/workflow-conductor` · `/cross-capability-probe` · `/business-closed-loop-check`（见 `runtime-skills/PINNED.md`）。

## 斜杠命令速查

| 命令 | 阶段 |
|------|------|
| `/sdd` | 主入口（推荐 · **固定挂载**） |
| `/workflow-conductor` | 已废弃别名 → 转发 `/sdd` |
| `/openspec-init` | 初始化项目 |
| `/setup-matt-pocock-skills` | 配置 issue tracker |
| `/grill-with-docs` | Phase 0 |
| `/cross-capability-probe` | Phase 0 跨能力交互（**固定挂载**） |
| `/opsx-explore` | 探索（可选） |
| `/opsx-propose` | Phase 1 |
| `/opsx-qc` | Phase 2 |
| `/opsx-apply` | Phase 3 |
| `/business-closed-loop-check` | Phase 3 闭环 hop 取证（**固定挂载**） |
| `/code-review` | Phase 4 |
| `/opsx-archive` | Phase 5 |
| `/opsx-sync` | 规约同步 |
| `/improve-codebase-architecture` | 架构体检 |
| `/setup-pre-commit` | 提交钩子（一次） |

## 新项目初始化时多拷的文件

`/openspec-init` 除原有 `CONTEXT.md` / `openspec/` / `docs/agents/` 外，还应确保：

- `docs/glossary.md`（机制术语；与领域 `CONTEXT.md` 分离）
- `.superpowers/sdd/progress.md`（台账模板）
- **CodeGraph 默认接线**（结构影响面）：复制 `templates/cursor-mcp-codegraph.json` 中的 `codegraph` 段到项目 `.cursor/mcp.json`（或合并）；运行 `scripts/ensure-codegraph.sh` 安装钉死版本；在目标仓执行 `codegraph init`（索引可再生，默认不入库）

可选：把 `~/.cursor/openspec-workflow/scripts/verify.py` 拷入仓库 `scripts/`，用于复跑门禁机械核对。

## 版本

- **上游**: openspec-workflow package `2.1.0`（同步自规则集，2026-10-19；含 `sdd-architecture-hardening` + 能力补全）
- **技能快照**: `UPSTREAM.md`（commit `9fb0161`）
- **本机备份**: `~/.cursor/openspec-workflow.bak-20261010-edge-case-test-quality`

---

## 本机适配差异清单（**必须逐条声明**，依据"运行时副本是派生副本"纪律）

本安装是规则集的**派生安装**，布局与仓库不同。以下差异为**环境适配**（非规则差异），逐条声明：

| 项 | 仓库 | 本安装（Cursor） | 处置 |
|---|---|---|---|
| 专家定义位置 | `.opencode/agents/` | `agents/`（安装脚本从 `.opencode/agents` 展平） | 顶层 `agents/` 为布局镜像；权威仍 `.opencode/agents/` |
| 技能位置 | `.opencode/skills/`（内置）+ `runtime-skills/`（固定斜杠） | 全局 `~/.cursor/skills/` | 必须跑 `install-agent-runtime.sh`；`pinned-skills` 核对挂载 |
| `grill-with-docs` | 上游 stub（委派 grilling + domain-modeling） | Cursor 增强版（Intent Pre-Pass + Phase 0 流程） | **有意保留**本机增强；不同步上游 stub |
| 台账/简报模板 | `.superpowers/` | `templates/superpowers/` | 已同步模板 |
| 运行时副本 | 用户作用域多处 | 正式比对点 = `~/.zcode/skills/openspec-sdd/SKILL.md` + `~/.cursor/skills/sdd/SKILL.md`（`invariants.json` 用 `~` 相对路径，校验器展开） | `revision` 与规则集比对 **PASS**；两份副本逐字节一致时 `copies` **PASS**；若 ZCode 路径改写造成字节差异则 `copies` **FAIL**（需排查，不再是「常 SKIP」） |

> **机械核对现状**（2026-11-16）：在规则集仓库根跑 `python3 scripts/verify.py all` → **17/17 通过**（含 `revision` / `pinned-skills` / `closed-loop`）。  
> Cursor 本机若只扫全局 skills 基线，`skills` 子命令可能因布局不可比而 SKIP/FAIL —— 以**仓库根**核对为准。
