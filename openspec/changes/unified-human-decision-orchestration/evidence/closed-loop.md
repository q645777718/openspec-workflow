# Closed Loop Hops: unified-human-decision-orchestration

> 取证方式：主入口集成测试（patched worker）+ 真实模块调用；不冒充 CodeGraph 语义查询。ZCode 真实宿主 UI 见 evidence/zcode-real-ui/；其他宿主仍为 NOT_EVALUATED。

| hop-id | 边 | 证据 | 备注 | 结论 |
|--------|----|------|------|------|
| H1 | 专家执行入口 → 决策门禁 | `test_pending_decision_stops_before_worker`：worker 未被调用 | fail-closed | WIRED |
| H2 | 运行时 → 决策请求持久化 | `test_worker_decision_request_persists_and_blocks`：DECISION_REQUIRED → PRESENTED | 无候选 | WIRED |
| H3 | 决策响应 → 门禁重校验 → 任务恢复 | `test_approved_decision_resumes_worker_and_is_in_prompt` | prompt 含批准 | WIRED |
| H4 | 阶段门禁 dispatch → 决策门禁 | `test_flow_gate_dispatch_blocks_and_then_passes` | FAIL→PASS | WIRED |
| H5 | 恢复入口 → 待审批保留/重呈现 | `test_resume_reports_blocked_for_pending_decisions` | 退出码 2 | WIRED |
| H6 | 决策层 → 上下文交接 | `HandoffTests.test_only_approved_cross_boundary` | 仅已批准 | WIRED |
