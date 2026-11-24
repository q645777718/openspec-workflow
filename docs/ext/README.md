# 扩展层（workflow extensions）

本目录承载**不改变核心状态机**的四个扩展能力：

| 能力 | 文档 | 入口 |
|------|------|------|
| 流程风险档位（light / standard / high） | [risk-profiles.md](risk-profiles.md) | `python3 scripts/risk_profile.py check --change-dir …` |
| 阶段化规则包 + 上下文负担量化 | [rule-packs.md](rule-packs.md) | `python3 scripts/rules_pack.py verify / compose / measure` |
| 多 Agent 任务图与协作闭环 | [multi-agent-tasks.md](multi-agent-tasks.md) | `python3 scripts/task_graph.py validate / next / handoff` |
| 安装诊断 + CI/PR 入口 | [install-and-ci.md](install-and-ci.md) | `python3 scripts/doctor.py` / `python3 scripts/ci_check.py` |
| 机判 vs 人判边界盘点 | [mechanical-constraints.md](mechanical-constraints.md) | 12 项要求的机械约束对照表 |

机器可读定义：`openspec/ext/risk-profiles.json`、`openspec/ext/rule-packs.json`、
`openspec/ext/task-graph.schema.json`。模板在 `templates/`（`risk-profile.md`、
`task-graph.json`、`task-review.md`、`handoff.md`、`ci-config.json`）。

## 与核心规则集的关系（必须读）

1. **不替换核心状态机**：workpad 仍是唯一状态源；`G0`/`G2`/`G3`/`G4`/`G5` 仍是 fatal 门禁；
   `reconcile` / drift / blocked / attempt 语义不变。
2. **不削弱门禁**：轻量档只减少**并列文档深度**，不跳过任何阶段门禁；高风险档增加专项证据。
3. **扩展层不新增第二套机制术语**：`风险档位` / `规则包` / `任务图` 在本目录中作为**扩展工件名**使用；
   核心机制术语（workpad / reconcile / drift / blocked / gate 分级 …）仍以
   [`docs/glossary.md`](../glossary.md) 为唯一定义点。
4. **未改三份核心规则文档**（`AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md`），原因见下方已知限制。

## 已知限制（不得静默省略）

- **运行时副本未同步 ⇒ 扩展能力在运行时入口不生效（死文档状态）**：
  `AGENTS.md` 规定运行时副本（用户作用域）的同步需用户**显式授权**。本次未获授权，
  因此没有改三份 revision 关键文档、也没有写 `~/.cursor` / `~/.zcode` 下的副本。
  扩展能力目前通过仓库内脚本、CI 与 README 可达；要在 `/sdd` 运行时自动生效，
  必须在获得授权后把扩展入口接进规则集并运行 `scripts/install-agent-runtime.sh`。
- **扩展入口未接进 `WORKFLOW.md` 命令表**：因为改 `WORKFLOW.md` 会改变派生 `revision`，
  而副本未获授权同步会使 `verify.py revision` FAIL。扩展入口改由
  [`README.md`](../../README.md) 与 [`.openspec-ci.json`](../../.openspec-ci.json) 接线。
  **触发条件**：下一次获得运行时副本写授权、或下一次规则变更类 change 时，必须把
  `risk_profile` / `rules_pack` / `task_graph` / `doctor` 命令补进执行文档命令表并重算 revision。
- **语义边界不做机判**：规则包的「禁读 / 中间推理隔离」、风险信号的业务影响、评审意见质量
  仍依赖人工/独立审查；脚本只核对形状、证据存在性与判定一致性。

## 自检

```bash
python3 scripts/ext_selftest.py                     # 扩展量具自证（好样本过 / 坏样本抓）
python3 -m unittest tests.test_workflow_ext -v      # 扩展单测（47 项）
python3 scripts/ci_check.py --config .openspec-ci.json
```
