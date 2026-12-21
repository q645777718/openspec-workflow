# Plan: osw plan —— 目标驱动规划器（A* + 每步重规划）

## Definition of Done（每条必须可判定）

| id | Given | When | Then | 验证命令 |
|----|-------|------|------|----------|
| D1 | 一个已 init 的 change（含 DoD 行） | 跑 `osw plan --json` | 返回非空动作路径，首步为 `advance:S0`（S0 前必经） | `pytest -q tests/test_osw_plan.py -k fresh_scaffold` |
| D2 | 执行了路径中一步（状态前进） | 再次 `osw plan` | 路径**重规划**：不再含已完成的动作，剩余路径变短 | `pytest -q tests/test_osw_plan.py -k replans_after_step` |
| D3 | 目标仓放 `pom.xml`（Maven 形状） | `osw plan` | 路径含 `maven-verify`；Python 仓含 `pytest-green`——计划随架构选型而变 | `pytest -q tests/test_osw_plan.py -k shape` |
| D4 | 目标仓 `.osw/actions.json` 声明自定义动作（post: `evidence:kafka`） | `osw plan --goal state:S6,evidence:kafka` | 路径含该自定义动作；非法注册表条目被拒绝并指明字段 | `pytest -q tests/test_osw_plan.py -k custom` |
| D5 | 任意状态下连跑两次 `osw plan` | 对比 | 输出逐字一致（确定性），且 `.harness/state.json` 哈希不变（只读） | `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` |
| D6 | change 未初始化 / 目标事实不可达 | `osw plan` | 干净单行错误（exit 1）/ 列出缺失事实（exit 2），无 traceback | `pytest -q tests/test_osw_plan.py -k clean_failure` |

## 反向用例（由验收方写，开发方不看）

| id | 场景 | 期望 |
|----|------|------|
| N1 | `.osw/actions.json` 缺 `id`/`pre`/`post` 字段 | 拒绝加载该条目，指明字段名，不崩溃 |
| N2 | `--goal` 指向任何动作都产生不了的事实 | exit 2，列出不可达事实，不给假路径 |
| N3 | 对 `plan` 前后各取一次 `osw state verify` | 哈希漂移为零（规划器只读） |
