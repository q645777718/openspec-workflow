# 对外接口兼容性

| 接口 | 变化 | 兼容策略 |
|------|------|----------|
| workflow_ctl verify | JSON 新增 status/problems；退出码增加 2（RUNNING） | 0 仍表示通过；1 仍表示失败；2 为新增 NOT EVALUATED，CI 不得当 pass |
| CostLedger.commit | 新增可选参数 priced/cost_source/estimate | 旧调用保持默认行为 |
| strategy_for | 强制隔离时拒绝弱化 | 非强制阶段行为不变 |
| capabilities.resolve | 新增模块 | 不影响既有 CLI |
