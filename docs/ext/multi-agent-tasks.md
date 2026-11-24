# 多 Agent 任务图与协作闭环

**目标**：把"任务拆分"从散文变成可机器检查的图：字段、依赖、写集、状态、评审、交接都有落点。
**唯一状态源仍是 workpad**；任务图是计划/协作记录，不是第二状态源。
字段声明 = [`openspec/ext/task-graph.schema.json`](../../openspec/ext/task-graph.schema.json)；
实现 = [`scripts/task_graph.py`](../../scripts/task_graph.py)；模板 = `templates/task-graph.json`。

## 1. 必填字段

每张任务必须有：

`task_id`（T01…）/ `title` / `goal` / `scope` / `inputs`（artifact + version/hash）/
`outputs` / `acceptance` / `owner`（专家 slug）/ `depends_on` / `write_set` /
`test_command` / `expected_evidence` / `collaboration` / `status` / `status_log`。

完成态另需：`handoff`（产物、未决项、阻塞项）+ `review`（Spec 轴 + Quality 轴）。
顶层：`authority: workpad`、`collaboration`（mode / rationale / platform_supports_parallel）、
全部完成后 `integration_review`。

状态取值：`pending / ready / running / blocked / review / done`。
状态迁移必须逐条写入 `status_log`，且末态 = `status`；非法迁移（如 pending→running）直接 FAIL。

## 2. DAG 规则

- 依赖必须存在、不得自依赖、不得有环；
- 依赖未全部 `done` 的任务不得标 `ready`；
- `done` 必须有：`outputs` 非空、验收条件非空、证据文件存在且含 `exit=0` / `Tests run…Failures: 0` / `OK`、
  Spec 与 Quality 两轴 `pass`、workpad 台账含该 task_id 的进度记录；
- `blocked` 必须有三段式 brief（缺什么 / 为什么阻塞验收 / 需要人做什么）。

## 3. 三种协作模式

| 模式 | 启用条件 | 机器约束 |
|------|----------|----------|
| `serial` 串行交接（默认） | 强依赖 / 共享文件 / 无法证明写集不重叠 | 同时 `running|review` 的写任务 ≤ 1；任务不得声明并行 |
| `read_only_parallel` 只读调研并行 | 调研、代码阅读、风险分析、测试方案等**不写代码** | 并行任务 `write_set` 必须为空；同时写任务 ≤ 1 |
| `isolated_parallel` 隔离代码并行 | 契约清楚、依赖可切分、写集不重叠 | 每任务声明 `worktree`；未完成且无祖先关系的任务写集**保守判重**；冲突 ⇒ FAIL |

**宿主能力不足时降级**：`platform_supports_parallel=false` 却声明并行 ⇒ FAIL（不得伪造并行）。
隔离并行模式下**不得同时运行串行写任务**（等价于共享写/伪并行）；写集冲突判定是保守的
（前缀包含 / glob 字面匹配），宁可误报也不放过重叠。

## 3.5 实际入口（/sdd 调用）

有 `task-graph.json` 时，Phase 3 **只能**通过入口门禁推进：

```bash
python3 scripts/flow_gate.py dispatch  --change-dir <change> --task T01 --repo <repo>
python3 scripts/flow_gate.py task-done --change-dir <change> --task T01 --repo <repo>
python3 scripts/flow_gate.py merge     --change-dir <change> --repo <repo>
```

- `dispatch`：DAG/依赖/写集/伪并行/owner/worktree 检查；未完成依赖 ⇒ FAIL；
- `task-done`：任务必须 `done`，输出文件存在、测试证据含执行结果、Spec/Quality 双轴 pass、
  workpad 有进度记录；
- `merge`：全部 done + 整体审查 pass + 重跑受影响 `test_command`；测试未执行 ⇒ NOT EVALUATED。

## 4. 隔离工作区流程

```bash
# 1) 创建独立 worktree（拒绝覆盖已存在路径）
scripts/worktree_iso.sh create --task T01 --path ../wt-T01 --base HEAD

# 2) 只在分配的写集内修改；提交前检查越界
scripts/worktree_iso.sh check --path ../wt-T01 --allow "src/a/,tests/a/"

# 3) 任务测试（本票）通过后，由集成者汇总、解决冲突、重跑受影响测试
# 4) 整体评审通过后才清理；默认不删除，需显式 --confirm
scripts/worktree_iso.sh clean --path ../wt-T01 --confirm
```

脚本**不自动删除**用户工作区、**不推送**远端、有未提交改动时拒绝清理。
写集检查按“精确路径或目录前缀”匹配（`src/a` 不会误匹配 `src/ab`）。
合并冲突或测试失败 ⇒ 任务置 `blocked` / 返工，不得标记完成。

## 5. 任务级双重评审

每个代码任务完成后两份轴评审，形状见 `templates/task-review.md`：

1. **Spec 轴**：需求/设计/任务/实现一致；未覆盖要求；scope creep。
2. **Quality 轴**：真实 diff、可读性、边界、测试有效性、安全/维护风险。

机器核对：`reviewer` ≠ `owner`（除非显式 `fix_authorized`）、`diff_sha` 为 40/64 hex 或
`NOT EVALUATED + 理由`、findings 有严重度/位置/状态、`pass` 时不得有 open 的 P0/P1。
**评审者不得替实现者改代码**；修复需单独分配任务并做范围化复审（`fix_authorized` + 复审 diff）。

任务全部完成后必须做一次 `integration_review`：跨任务接口、共享状态、重复实现、契约兼容、
完整测试结果。**单任务也必须有整体审查**（不能因为只有一张票就跳过）。整体审查 `not_evaluated`
时**不得宣称交付完成**。

## 6. 协作状态可追踪

每个任务记录：输入版本、Agent/角色与协作模式、启动/结束/阻塞、修改文件、实际测试命令与结果、
评审结果、未决问题与下一步、交接产物位置。

交接文件形状见 `templates/handoff.md`，核对：
`python3 scripts/task_graph.py handoff --file <handoff.md>`。
handoff 不是总结文件；状态仍写回 workpad。

## 7. 单/多 Agent 对照（评测）

记录文件 = [`eval/collaboration/results.json`](../../eval/collaboration/results.json)；
校验/汇总 = `eval/collaboration/runner/collab_eval.py`。

字段：完成时间、token/成本、返工轮数、有效缺陷/遗漏、误报、无依据扩展、文件冲突数、
测试通过、评审发现数与修复数。**至少 3 组、single+multi 各至少 1 次、输入 hash 可比**；
重复 < 2 ⇒ 只能标 `exploratory`，不得做强结论。

当前状态：`not_evaluated`（本机未执行对照实验）；不得写成"多 Agent 有稳定收益"。

## 8. 校验边界

**机判**：字段齐备、DAG、状态链、写集冲突、证据文件与执行标记、评审形状与阻塞项、交接节形状。
**人判**：任务拆分是否合理、写集是否真的覆盖改动、评审意见质量、并行是否真的互不干扰。
