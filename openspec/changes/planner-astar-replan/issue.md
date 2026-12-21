# Issue: osw plan —— 目标驱动规划器（A* + 每步重规划）

## 需求来源

- 原话：借鉴 embabel-agent 的差异化设计——A* 规划 + 每步重规划解决 FSM 框架
  "能力写死在图里"的可组合性问题（加新动作/领域类型即扩展系统，不用改流程定义）；
  希望工作流从一个需求进来，在架构选型、业务需求接入、以及测试上都真实创新。
- 约束：**轻量级改动**——不移植框架，移植思想。

## 现状（可核对）

- 相关文件：`scripts/osw_next.py`（阶段上下文供给）、`scripts/osw_state.py:PHASES/REQUIRED`
- 现有行为：`osw next` 按**静态阶段表**给出"现在看什么"；推进路径写死在 `PHASES` 线性序里。
  新增一种门禁动作（如 Maven 构建）或目标（如 kafka-integration 证据）需要改 Python 代码；
  面对不同形状的仓库（Python / Maven / Node），`osw next` 给出的指引完全相同——
  即 FSM 框架的"能力写死在图里"。

## 用户可感知变化

- `osw plan` 从**当前事实**（阶段、产物、检查绿、DoD 条目）到**目标**（S6 发布 + 附加证据）
  计算最短动作路径，并给出"下一步执行什么"；每执行一步后重新规划（OODA）。
- 仓库形状决定可选动作：Maven 仓出现 `maven-verify`，Node 仓出现 `node-test`——
  **计划随架构选型而变**，而不是同一张静态表。
- 目标仓可在 `.osw/actions.json` 里**声明自定义动作**（前置/后置事实 + 命令），
  不改 osw 代码即可扩展规划空间——业务需求接入即加注册表条目。
- 规划器**只读**：不改状态机、不写任何文件；状态机仍是唯一执法者，规划器只负责"想"。

## 复现方式

```bash
.venv/bin/python scripts/osw.py plan --help   # 现在没有 plan 子命令
.venv/bin/python scripts/osw.py next --change openspec/changes/<name>   # 静态表，与仓库形状无关
```

## 影响面

- 涉及模块：新增 `scripts/osw_plan.py`；`scripts/osw.py` 接线子命令；`README.md` 命令行；
  新增 `tests/test_osw_plan.py`
- 是否破坏兼容：否（纯新增；既有命令与状态机不动）
- 是否需要迁移：否
