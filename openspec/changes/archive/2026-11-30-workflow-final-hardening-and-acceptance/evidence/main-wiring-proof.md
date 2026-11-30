# 主流程接线证明

| 入口 | 命令 | 结果 |
|------|------|------|
| /sdd 阶段入口 | `flow_gate.py start --phase 0` | PASS；能力策略解析；决策门禁 enforced |
| 阶段出口 | `flow_gate.py phase --phase 0` | PASS（需求基线/决策/风险档位） |
| 验证入口 | `workflow_ctl.py verify --run-dir /tmp/nonexistent-audit-run` | NOT_STARTED / exit 1 |
| 真实运行 | `controller test: cmd_run + workflow_ctl verify` | VERIFIED / exit 0 |
| 复用入口 | `code_assets.analyze → verify_applied` | NEW/REUSE 证据校验 |
| 隔离入口 | `workflow_run.execute → strategy_for` | 强制 FRESH_CONTEXT |
