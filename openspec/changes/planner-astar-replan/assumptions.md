# Assumptions: planner-astar-replan

**Change**: `planner-astar-replan`
**Owner**: `engineering-software-architect`

> 假设台账。状态域：open | validated | invalidated | expired

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 7 阶段 × 常量动作的规划空间有界（≤ 2^12 状态），A\* 无需启发式调参 | 阶段数固定、每阶段动作数固定 | 若空间爆炸，需引入分区或分层规划 | `pytest -q tests/test_osw_plan.py -k budget_exceeded_is_explicit` | architect | validated | 2026-12-31 |
| A2 | 规划器只读即可用：人类/agent 会按建议逐步执行并重跑 | 既有 `osw run auto` 已承担执行职责 | 若无人执行，规划器沦为装饰 | `test_replans_after_step`（执行一步后路径变短） | architect | validated | 2026-12-31 |
| A3 | 目标仓 `.osw/actions.json` 是业务接入的合理落点 | 与 `.harness/` 同级，属仓内配置 | 若业务方不愿写仓内文件，需改为 CLI 参数 | `test_custom_action_enters_plan` | architect | validated | 2026-12-31 |
| A4 | 形状按「最强特异信号」判优先级足以覆盖混合仓 | 本仓同时有 `package.json` 与 `requirements-dev.txt` | 若混合仓误判，构建命令必错 | `test_node_repo_requires_test_script` | architect | validated | 2026-12-31 |
| A5 | 状态机不需要为规划器新增任何字段 | 事实全部可从现有产物推导 | 若需新增事实源，须改 `osw_state` | `test_readonly_and_deterministic` | architect | validated | 2026-12-31 |
