# Test Strategy: planner-astar-replan

## 1. 范围

控制面：事实提取 → 动作注册表（含形状选型与自定义动作）→ A* 最优路径 → 每步重规划。
被测对象是 `scripts/osw_plan.py`（纯函数 + 只读 CLI）；状态机 `osw_state` 不动。

## 2. 层次

| 层 | 内容 | 命令 |
|----|------|------|
| L1 单元 | A* 最优性 / 不可达 / 空目标 / 前置不满足 / 预算耗尽 | `.venv/bin/python -m pytest -q tests/test_osw_plan.py -k AstarUnitTests` |
| L2 行为 | D1 起步路径、D2 重规划、D3 形状选型、D4 自定义动作与违规拒绝 | `.venv/bin/python -m pytest -q tests/test_osw_plan.py` |
| L3 契约 | D5 只读+确定性、D6 干净失败与退出码、`--json` 结构 | `.venv/bin/python -m pytest -q tests/test_osw_plan.py -k "ReadOnly or Clean or Json"` |
| L4 接线 | `osw.py plan` 子命令透传（含 `--help` 不被父解析器吃掉） | `.venv/bin/python scripts/osw.py plan --help` |
| L5 集成 | 本 change 自身用 `osw plan` 走完 S2→S6（规划器规划自己） | 见「自证闭环」 |

## 3. 可证伪

- 只加「下一阶段」的 advance 动作 → S2 时 `state:S5` 不可达 → 必须 exit 2（已回归）
- 动作注册表不按阶段自然序排列 → S0 起步首个建议是「写 review.md」→ 用例必须红（已回归）
- `pre: []` 被当成「缺字段」→ 无前置动作无法注册（已回归）
- `--json` 的 `next` 未做 frozenset→list 转换 → TypeError（已回归）
- 目标已达成时误报「不可达」→ 退出码 0 而非 2（已回归）

## 4′. 故障推导信号

| 信号 | 是否触发 | 证据/理由 |
|------|----------|-----------|
| 假完成 | 是 | 计划声称可达但路径中有动作前置不满足 ⇒ `test_requires_preconditions` |
| 入口错配 | 是 | 形状判成 node 却无 test 脚本 ⇒ `test_node_repo_requires_test_script` |
| 负例误判 | 是 | 违规注册表被静默丢弃 ⇒ `test_duplicate_and_bad_kind_rejected` |
| 链路断裂 | 是 | 跳步 advance 造边 ⇒ `test_fresh_scaffold_has_path` |
| 返工膨胀 | 是 | 重规划后路径未变短 ⇒ `test_replans_after_step` |
| 范围混淆 | 是 | 规划器写 state.json ⇒ `test_readonly_and_deterministic` |

## 4″. 反向验证

| 项 | 结论 |
|----|------|
| 不可达目标不得给假路径 | 抓住（exit 2 + 列出缺失事实） |
| 规划器只读 | 抓住（state.json 哈希不变、无新文件） |
| 预算耗尽 ≠ 不可达 | 抓住（`PlanError` 而非 `None`） |
| 自定义动作前置必须先满足 | 抓住（`index(custom) > index(python-verify)`） |

## 自证闭环

```bash
.venv/bin/python scripts/osw.py plan --change planner-astar-replan          # 给出下一步
.venv/bin/python scripts/osw.py review check --change planner-astar-replan  # S3
.venv/bin/python scripts/osw.py check --profile core --out .../checks.json   # S4
.venv/bin/python scripts/osw.py verify --change planner-astar-replan        # S5
.venv/bin/python scripts/osw.py ship --change planner-astar-replan          # S6
```

每步执行后重跑 `osw plan`，确认剩余路径变短且不含已完成动作。

## 非功能测试范围

| 类别 | 适用 | 状态 | 方法 / 证据 |
|---|---|---|---|
| 回归（存量用例） | 是 | 已执行 | `.venv/bin/python -m pytest -q tests/` → 821 passed / 5 skipped |
| 性能 | 否 | N/A | 规划空间为 7 阶段 × 常量动作，状态数 ≤ 2^12；`MAX_EXPANSIONS=20000` 已封顶，无热路径 |
| 并发 | 否 | N/A | 纯只读计算，无共享写入；并发安全由「不写任何文件」这一更强性质覆盖 |
| 安全/权限 | 否 | N/A | 不执行动作、不解析外部输入为代码；仅读 JSON 并做 schema 校验 |
| 可观测性 | 否 | N/A | 无新增指标契约；输出为人读路径 + `--json` 结构化 |
