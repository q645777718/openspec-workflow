# 扩展层（workflow extensions）

本目录承载**不改变核心状态机**的四个扩展能力：

| 能力 | 文档 | 入口 |
|------|------|------|
| 流程风险档位（light / standard / high） | [risk-profiles.md](risk-profiles.md) | `python3 scripts/risk_profile.py check --change-dir …` |
| 阶段化规则包 + 上下文负担量化 | [rule-packs.md](rule-packs.md) | `python3 scripts/rules_pack.py verify / compose / measure` |
| 多 Agent 任务图与协作闭环 | [multi-agent-tasks.md](multi-agent-tasks.md) | `python3 scripts/task_graph.py validate / next / handoff` |
| 安装诊断 + CI/PR 入口 | [install-and-ci.md](install-and-ci.md) | `python3 scripts/doctor.py` / `python3 scripts/ci_check.py` |
| 阶段入口接线 | [flow-entry.md](flow-entry.md) | `python3 scripts/flow_gate.py start/phase/dispatch/task-done/merge/done` |
| change 脚手架 | [flow-entry.md](flow-entry.md) §4.5 | `python3 scripts/new_change.py --target … --tier …` |
| 目标仓安装/升级 | [install-and-ci.md](install-and-ci.md) | `python3 scripts/targetctl.py init/check/upgrade/uninstall` |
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

- **运行时副本已窄同步**：已备份后更新 `~/.cursor` / `~/.zcode` 的 `/sdd`、conductor 与脚本/规则/模板；
  未跑全量 `install-agent-runtime.sh`（预览会删除 1173 项，含旧 change 副本）。`verify.py revision`、
  `pinned-skills`、安装副本 `flow_gate start` 均实测 PASS。
- **扩展入口未接进 `WORKFLOW.md` 命令表**：改 `WORKFLOW.md` 会改变派生 `revision`，需要再次同步
  运行时副本；本次未做规则层变更。扩展入口由 [`README.md`](../../README.md)、`/sdd` 与
  [`.openspec-ci.json`](../../.openspec-ci.json) 接线。
  **触发条件**：下一次规则变更类 change 或再次同步运行时副本时，必须把
  `risk_profile` / `rules_pack` / `task_graph` / `doctor` 命令补进执行文档命令表并重算 revision。
- **语义边界不做机判**：规则包的「禁读 / 中间推理隔离」、风险信号的业务影响、评审意见质量
  仍依赖人工/独立审查；脚本只核对形状、证据存在性与判定一致性。

## 自检

```bash
python3 scripts/ext_selftest.py                     # 扩展量具自证（好样本过 / 坏样本抓）
python3 scripts/e2e_flow_demo.py                    # 临时目标仓 E2E：轻量 + 多任务隔离 + 汇合
python3 -m unittest tests.test_workflow_ext -v      # 扩展单测（53 项）
python3 -m unittest tests.test_flow_integration -v  # 入口集成（12 项）
python3 scripts/ci_check.py --config .openspec-ci.json
```
