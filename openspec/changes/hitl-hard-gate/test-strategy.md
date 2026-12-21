# Test Strategy: hitl-hard-gate

## 1. 范围

控制面：决策门禁的 fail-closed 语义、三个执法点（`osw state advance` / `osw run` / `osw ship`）、
`verify.py decision` 升 FAIL、`osw new` 自动初始化、决策存储防篡改。

## 2. 层次

| 层 | 内容 | 命令 |
|----|------|------|
| L1 单元 | `require_decisions_ok` 的四种结果（放行 / 未初始化 / 缺决策 / 失效） | `.venv/bin/python -m pytest -q tests/test_hitl_hard_gate.py -k "unconfigured or missing or approved"` |
| L2 命令面 | `osw state advance` / `osw run collect` / `osw ship` 的阻断与放行 | `.venv/bin/python -m pytest -q tests/test_hitl_hard_gate.py -k "advance or force or ship"` |
| L3 门禁 | `verify.py decision` 对未配置活动 change 判 FAIL，归档豁免 | `.venv/bin/python -m pytest -q tests/test_hitl_hard_gate.py -k verify_decision` |
| L4 初始化 | `osw new` 自动写 `.flow/decision-gate.json` | `.venv/bin/python -m pytest -q tests/test_hitl_hard_gate.py -k new_autoinits` |
| L5 回归 | 既有 osw / workflow 套件不回归 | `.venv/bin/python -m pytest -q tests/` |

## 3. 可证伪

- 未初始化却放行 ⇒ 失败（这是本 change 的核心）
- 缺某类决策却放行 ⇒ 失败
- 决策全部获批却仍阻断（误伤）⇒ 失败
- S4（无必需类型）被误判阻断 ⇒ 失败
- 归档 change 被追溯判红 ⇒ 失败

## 4′. 故障推导信号

| 信号 | 识别 | 触发证据 | 应推导用例 | 断言口径 | 层次 | 环境 | AS-id |
|------|------|----------|------------|----------|------|------|-------|
| S1 | 假完成：0 条决策却 ship 成功 | 未初始化 change 调 `require_decisions_ok` 抛错 | `test_unconfigured_blocks` | 抛 StateError 且含 `decision_ctl.py init` | L2 | 临时仓 | AS-1 |
| S2 | 入口错配：库层放行、命令层阻断 | `osw state advance` 未配置返回非 0 | `test_cli_advance_blocks_unconfigured` | 退出码非 0 且 stderr 含「决策门禁」 | L2 | 临时仓 | AS-2 |
| S3 | 负例误判：归档 change 被追溯 | 归档 change 的 `check_decisions` 行 | `test_archived_exempt` | decision 行状态为 PASS | L1 | 临时仓 | AS-3 |
| S4 | 链路断裂：阶段键 `S0` 与 `0` 错配 | 未归一化时 `require_decisions_ok` 不抛错 | `test_unconfigured_blocks` | 归一化后抛错并点名 `requirement_scope` | L1 | 临时仓 | AS-4 |
| S5 | 返工膨胀：20 个既有测试失败 | 全量套件 | 逐个确认是夹具缺配置而非回归 | `pytest -q tests/` 全绿 | L3 | 仓库 | AS-5 |
| S6 | 范围混淆：查询层阻断 | `evaluate` 保持纯查询 | `test_unconfigured_mode_does_not_require_types` | unconfigured 时 evaluate.ok 为真 | L1 | 临时仓 | AS-6 |
| S7 | 入口旁路：`--force` 跳过决策 | `osw state advance --force` | `test_force_does_not_bypass_decisions` | 退出码非 0 且状态未推进 | L2 | 临时仓 | AS-7 |

## 4″. 反向验证

| 变异 | 用例 | 结果 | 结论 |
|------|------|------|------|
| 去掉 `unconfigured` 阻断分支 | `test_unconfigured_blocks` | `StateError` 未抛出 ⇒ 测试红 | 抓住 |
| 去掉阶段键归一化 | `test_unconfigured_blocks` | `required` 为空 ⇒ 测试红 | 抓住 |
| `ship` 把门禁移到写 MANIFEST 之后 | `test_ship_blocks_missing` | MANIFEST.json 存在 ⇒ 测试红 | 抓住 |
| 把 `decision` 加回 `ADVISORY_CHECKS` | `test_verify_decision_fatal` | 状态 PASS ≠ FAIL ⇒ 测试红 | 抓住 |
| 去掉 `--force` 前置门禁 | `test_force_does_not_bypass_decisions` | 状态被推进 ⇒ 测试红 | 抓住 |

## 非功能测试范围

| 类别 | 适用 | 状态 | 方法 / 证据 |
|---|---|---|---|
| 回归（存量用例） | 是 | 已执行 | `.venv/bin/python -m pytest -q tests/` → 812 passed / 5 skipped |
| 性能 | 否 | N/A | 门禁是几次 JSON 读 + 内存比对，无热路径；单次 < 50ms |
| 并发 | 否 | N/A | 决策存储由 `DecisionStore` 自行保证；本 change 不新增写入路径 |
| 安全/权限 | 是 | 已执行 | 未初始化/缺决策一律阻断；`--force` 不跳过；L3 必须哈希绑定 |
| 可观测性 | 是 | 已执行 | 阻断时输出 `mode`、缺失类型名与可直接复制的补救命令 |
