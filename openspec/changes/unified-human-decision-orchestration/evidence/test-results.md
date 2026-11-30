# Test Results

## 汇总

| 项 | 值 |
|----|-----|
| 命令 | `python3 -m unittest discover -s tests -p 'test_*.py'` |
| 时间 | 2026-11-30T14:52:00Z |
| 通过 | 333 |
| 失败 | 0 |
| 跳过 | 5 |

## 明细

| 测试 ID | 结果 | 证据 |
|---------|------|------|
| test_matrix_loads_and_declares_19_types | pass | evidence/regression-results.json |
| test_cursor_claude_codex_never_h2_h3 | pass | evidence/regression-results.json |
| test_l3_agent_mediated_trust_denied | pass | evidence/negative-test-results.json |
| test_wrong_challenge_rejected | pass | evidence/negative-test-results.json |
| test_idempotent_duplicate_response | pass | evidence/negative-test-results.json |
| test_hash_drift_invalidates_and_expiry | pass | evidence/negative-test-results.json |
| test_approval_does_not_cross_tasks | pass | evidence/negative-test-results.json |
| test_pending_decision_stops_before_worker | pass | evidence/main-wiring-proof.md |
| test_worker_decision_request_persists_and_blocks | pass | evidence/main-wiring-proof.md |
| test_approved_decision_resumes_worker_and_is_in_prompt | pass | evidence/main-wiring-proof.md |
| test_flow_gate_dispatch_blocks_and_then_passes | pass | evidence/main-wiring-proof.md |
| test_resume_reports_blocked_for_pending_decisions | pass | evidence/main-wiring-proof.md |

## 跳过

- 4 项需真实模型（`OPENSPEC_REAL_MODEL=1`）
- 2 项需 Docker（`OPENSPEC_DOCKER_TESTS=1`）
