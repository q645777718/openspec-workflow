# 阶段入口：flow_gate（真实工作流接线）

`/sdd` 与 `/workflow-conductor` 在每个阶段入口**必须**调用本门禁。它把风险档位、规则包、
任务图状态机接到实际流程，而不是让 Agent "记得读文档"。

实现：[`scripts/flow_gate.py`](../../scripts/flow_gate.py)；规则：[`risk-profiles.md`](risk-profiles.md)、
[`rule-packs.md`](rule-packs.md)、[`multi-agent-tasks.md`](multi-agent-tasks.md)。

## 1. 命令

```bash
# Phase 0 开始（风险档位 + core/phase-0 规则包 + route）
python3 scripts/flow_gate.py start --change-dir openspec/changes/<name> --phase 0

# 任意阶段开始（core + phase-N 规则包；未知 phase 直接 FAIL）
python3 scripts/flow_gate.py phase --change-dir <dir> --phase N

# Phase 3：有 task-graph.json 时
python3 scripts/flow_gate.py dispatch  --change-dir <dir> --task T01 [--repo <repo>]
python3 scripts/flow_gate.py task-done --change-dir <dir> --task T01 [--repo <repo>]
python3 scripts/flow_gate.py merge     --change-dir <dir> --repo <repo>

# Phase 4 完成 / Phase 5 归档
python3 scripts/flow_gate.py done     --change-dir <dir> --repo <repo>
python3 scripts/flow_gate.py archived --change-dir <dir>

# 查看当前 route / 已加载规则包 / 任务图状态
python3 scripts/flow_gate.py status --change-dir <dir>
```

## 2. 退出码与失败处理

| 退出码 | 状态 | 允许的动作 |
|--------|------|-----------|
| 0 | PASS | 才能启动该阶段 skill |
| 1 | FAIL | 停止；按 `return` 退回/修复；不得继续派发 |
| 2 | BLOCKED / NOT EVALUATED | 停止并如实汇报；不得跳过、不得当 pass |

典型 FAIL/BLOCKED：

- 缺 `risk-profile.md` 或声明档位低于计算档位（有风险但证据不足）；
- 未知 phase / 缺 `.flow/route.json`（没走 start）/ 规则包完整性失败；
- 任务图 DAG 环、依赖未完成、写集冲突、伪并行、输出文件缺失、证据/评审缺失；
- `merge` 时受影响测试失败，或测试未实际执行（NE，不是 pass）。

## 3. 产物

- `.flow/route.json`：tier、required_gates（G0–G4）、archive_gate（G5）、required_artifacts、信号判定；
- `.flow/load-phase-N.json`：`loaded=["core","phase-N"]`、anchors、tokens、测量方法；
- `.flow/rules-phase-N.md`：解析后的规则包（直接喂给子 Agent）；
- `.flow/dispatch-Txx.json` / `.flow/task-done-Txx.json` / `.flow/merge.json` / `.flow/merge-tests.log`。

**token 口径**：本机无 `tiktoken` 时使用 `approx:cjk+ascii/4`，输出中明确标注；不得写成精确 token。

## 4. 门禁基准哈希

`done` / `archived` 会用工作流安装中的 `verify.py` 复算 G0/G2/G3/G4（归档加 G5）的
`baseline-hash`，与 workpad 记录比对：

- 不一致 ⇒ FAIL（门禁 PASS 不是基于当前版本产物）；
- 不可复算（缺产物/契约落地集/归档目录）或缺门禁记录行 ⇒ **NOT EVALUATED**，不得返回 PASS；
- 仅当 `openspec/config.yaml` 的该门禁声明 `na_rule`，且 workpad 行有可核对 `N/A: 理由` 时，
  才接受 N/A；缺少 paths/文件本身**不会**自动变成 N/A；
- G4 使用契约『落地文件集』动态复算；G5 使用归档目录 `openspec/changes/archive/{name}/**` 复算。

## 4.5 创建 change 脚手架

```bash
python3 scripts/new_change.py --target <target-repo> --name <change> --tier light --title "一句话"
# 生成的风险信号默认全部“未知” ⇒ start 会要求逐项评估，不会默认走 light
python3 "<WORKFLOW>/scripts/flow_gate.py" start --change-dir <target>/openspec/changes/<change>
```

## 5. 与 `/sdd` 的接线

`runtime-skills/sdd/SKILL.md` 与 `runtime-skills/workflow-conductor/SKILL.md` 已加入
「阶段入口硬接线（flow_gate · 必须执行）」节：每阶段开始调用 `start`/`phase`；Phase 3 按
`dispatch → task-done → merge`；Phase 4/5 用 `done/archived`。旧安装缺 `flow_gate.py` 时必须
`blocked` 并升级，不允许回退成"只读文档"。

## 6. 限制

- 语义判断（需求理解、架构合理性、评审充分性）仍由人工/专家审查，不是机判；
- `merge` 只重跑任务声明的 `test_command`，不证明测试覆盖充分；
- 自动调度未实现：宿主不提供可靠 Agent 接口时，只保证状态机/命令入口/交接可运行，不伪造自动并行。
