# 业务闭环 hop 证据

| hop-id | 边 | 来源 | 结论 | 处置 |
|--------|----|------|------|------|
| H1 | flow_gate → requirement gate | IX1 / AS-FH06-1 | WIRED | 测试 `RequirementGateTests` |
| H2 | workflow_run → CostLedger | IX2 / AS-FH01-1 | WIRED | 测试 `CostGovernanceTests` |
| H3 | record_search → verify_applied | IX4 / AS-FH05-1 | WIRED | 测试 `ReuseVerificationTests` |
| H4 | 宿主适配器 → DecisionGate | IX5 / AS-FH07-1 | WIRED（ZCode） | 真实弹窗 APPROVED |
| H5 | strategy_for → workflow_run | IX6 / AS-FH08-1 | WIRED | 测试 `ContextIsolationTests` |
