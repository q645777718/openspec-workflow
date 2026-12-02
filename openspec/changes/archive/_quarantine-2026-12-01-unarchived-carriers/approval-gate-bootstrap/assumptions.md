# Assumptions: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**Owner**: product-manager

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 负责人愿意在首次启动确认审批通道与 reviewer | 用户要求 | 无法 READY，启动停在 PENDING | `bootstrap confirm` 弹窗确认 | product-manager | open | 2026-12-01 |
| A2 | 非 ZCode 宿主没有已验证的通用提问工具 | 未发现等价接口 | 误判弹窗，可能自批 | `intent_gate.py host` + 人工复核 | engineering-software-architect | validated | 2026-12-01 |
| A3 | 既有 9 条试点结论不因 bootstrap 改写 | 范围约束 | 结论漂移 | 报告与 decisions 台账核对 | project-manager-senior | validated | 2026-12-01 |
