# 提案: planner-astar-replan

## 为什么

osw 的推进路径写死在 `PHASES` 线性序里：新增一种门禁动作（如 Maven 构建）或
新增一类目标（如 kafka 集成证据）都要改 Python 代码；面对不同形状的仓库
（Python / Maven / Node），`osw next` 给出的指引完全相同。这正是 FSM 框架
「能力写死在图里」的可组合性问题。

embabel-agent 的差异化内核给出了另一条路：**动作 = 类型化前置/后置条件**，
规划器在动作图上做 A*，每完成一个动作就重规划（OODA）——加动作/领域类型即扩展系统，
不改流程定义。

## 改什么

1. 新增 `scripts/osw_plan.py`：事实提取 → 动作注册表 → A* → 每步重规划，纯只读。
2. `osw.py` 接线 `plan` 子命令（透传 argparse，`--help` 不被父解析器吃掉）。
3. 仓库形状检测（Python / Maven / Node）决定构建类动作的**选型**。
4. 目标仓 `.osw/actions.json` 注册自定义动作（schema 校验，违规条目拒绝并指明字段）。
5. `tests/test_osw_plan.py` 23 例回归 + 本 change 的 `test-strategy.md`。

## 影响

- 兼容性：纯新增。既有 `next` / `run` / `check` / `verify` / `ship` 语义零改动。
- 状态机：`S0..S6` 仍是唯一执法者；规划器只读，不改任何文件。
- 迁移：无。
