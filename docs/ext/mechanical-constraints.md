# 关键执行行为的机械约束盘点

本表回答："哪些要求以前只是 Agent 需要记得做，现在能被脚本检查？"
**机判只核对形状与证据存在性；语义质量仍由人工/专家审查**（每行都写明边界）。

| # | 要求 | 机械约束 | 入口 | 机判边界（不做什么） |
|---|------|----------|------|----------------------|
| 1 | 被派发任务有明确输入/输出/验收/证据 | 任务图必填字段；输入带版本/hash；验收非空 | `task_graph.py validate --stage plan` | 不判断验收条件是否覆盖业务 |
| 2 | 阶段门禁引用本次真实命令与结果 | 门禁行 `baseline-hash` 12 hex + `verified=true`；风险档位完成态复核 | `risk_profile.py check --stage done`；既有 `verify.py workpad` | 不重跑门禁命令 |
| 3 | Agent 声称的测试有运行记录 | 证据文件必须存在且含 `exit=0` / `Tests run…Failures: 0` / `OK`；N/A 不算 | `task_graph.py validate --stage done`；`risk_profile.py` | 不判断测试是否测到正确行为 |
| 4 | handoff 含未决项与阻塞项 | `templates/handoff.md` 七节齐全；测试节含 exit/NE；未决/阻塞须"无"或逐条 | `task_graph.py handoff --file` | 不判断未决项是否完整 |
| 5 | 并行任务写集不冲突 | 三种模式约束；隔离并行写集保守判重；无 worktree/宿主不支持 ⇒ FAIL | `task_graph.py validate` | 保守判定会误报；不证明运行期真的不冲突 |
| 6 | 代码评审检查了实际 diff | `review.spec/quality.diff_sha` 40/64 hex 或 NE+理由；reviewer≠owner；pass 时无 open P0/P1 | `task_graph.py validate --stage done` | 不验证 diff 内容质量 |
| 7 | 门禁 PASS 基于当前版本产物 | 既有 `verify.py workpad` 复算 baseline-hash；drift 五步 | `verify.py workpad` / `reconcile` | 不判断内容是否更好 |
| 8 | 规则按阶段加载且核心不变量在 | 规则包锚点可解析、无重复节、核心不变量齐、每阶段含门禁与执行节、体积下降 | `rules_pack.py verify` | 不判断加载后模型是否真的遵守 |
| 9 | 轻量路线不绕过门禁 | 硬信号拦截、必需产物/门禁/测试证据 | `risk_profile.py check --stage done` | 不判断"低风险"事实是否真实 |
| 10 | NOT EVALUATED 不被当 PASS | CI 映射 0/1/2；允许未评估仍保留状态 | `ci_check.py` | 不判断未评估原因是否合理 |
| 11 | 现有盲测样本不被删改 | B01–B13 与答案键字节基线 | `holdout_eval.py check` | 不判断新增样本质量 |
| 12 | 安装/环境缺失可诊断 | Python/git/文件/revision/挂载/可选依赖 | `doctor.py` | 不自动修复 |

## 入口统一

上述检查由 `scripts/flow_gate.py` 在阶段入口统一调用；**未走 flow_gate 的阶段派发视为无效**。
`/sdd` 与 conductor 已接线，失败状态（FAIL / BLOCKED / NOT EVALUATED）不得放行。

## 仍需人工/专家判断（明确边界）

- 需求是否真正对齐、澄清问题是否该问（意图评测只给评分表，不替代语义判分）；
- 风险信号证据的业务真实性、影响面评估；
- 代码质量、测试有效性、评审意见质量与对抗充分性；
- 多 Agent 拆分是否合理、并行是否真的互不干扰、协作收益是否成立；
- 运行时副本同步授权与安装动作。

## 与核心校验器的关系

本表第 2、7 项复用既有 `verify.py workpad` / `reconcile`，不新增第二套哈希/状态机制。
其余项由扩展脚本承担，**不修改** `verify.py` 的子命令集合，因此不影响
`verify.py commands` 的 42↔42 命令表一致性。
