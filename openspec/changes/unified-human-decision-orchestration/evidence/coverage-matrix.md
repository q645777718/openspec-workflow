# Coverage Matrix: unified-human-decision-orchestration

**Change**: `unified-human-decision-orchestration`
**Owner**: `testing-integration`

> 状态使用 `wired`：测试已通过，但独立验收/真实宿主证据未完成，故不冒充 `passing`。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-R1 | 组件初始化 | 未知类型 | test_matrix_loads / test_unknown_type_is_rejected | L1 | `python3 -m unittest tests.test_unified_decision` → OK | wired |
| REQ-R2 | 能力探测 | 无标记声称 H3 | test_cursor_claude_codex_never_h2_h3_neg | L1 | 同上 → OK | wired |
| REQ-R3 | 矩阵/门禁 | L3 缺失 | test_declared_applicable_type_missing_blocks_neg | L2 | 同上 → OK | wired |
| REQ-R4 | 协议 | 推荐自动生效 | test_l3_presents_and_pending_blocks_neg | L1 | 同上 → OK | wired |
| REQ-R5 | 暂停/恢复 | 未批调模型 | test_pending_decision_stops_before_worker | L2 | `python3 -m unittest tests.test_decision_wiring` → OK | wired |
| REQ-R6 | 去重/切换 | 宿主切换自动批准 | test_dedupe_same_request / test_pending_is_preserved_and_rehosted | L2 | 同上 → OK | wired |
| REQ-R7 | 安全 | 伪造/漂移/重放 | test_reject/ test_hash_drift / test_wrong_challenge | L1 | 同上 → OK | wired |
| REQ-R8 | 证据诚实 | 缺宿主 | host-capability-matrix | L3 | `scripts/verify.py decision` → PASS | wired |
| REQ-R1 | 组件初始化 | 负：未知决策类型被拒 | test_unknown_type_is_rejected | L1 | `python3 -m unittest tests.test_unified_decision` → OK | wired |
| REQ-R2 | 能力探测 | 负：无标记声称 H3 | test_cursor_claude_codex_never_h2_h3 | L1 | 同上 → OK | wired |
| REQ-R3 | 矩阵/门禁 | 负：L3 缺失仍放行 | test_declared_applicable_type_missing_blocks | L2 | 同上 → OK | wired |
| REQ-R4 | 协议 | 负：推荐自动生效 | test_l3_presents_and_pending_blocks | L1 | 同上 → OK | wired |
| REQ-R5 | 暂停/恢复 | 负：未批调模型 | test_pending_decision_stops_before_worker_neg | L2 | `tests.test_decision_wiring` → OK | wired |
| REQ-R6 | 去重/切换 | 负：宿主切换自动批准 | test_pending_is_preserved_and_rehosted | L2 | 同上 → OK | wired |
| REQ-R7 | 安全 | 负：伪造/漂移/重放通过 | test_wrong_challenge_rejected / test_hash_drift_invalidates_and_expiry | L1 | 同上 → OK | wired |
| REQ-R8 | 证据诚实 | 负：缺宿主却标 PASS | host-capability-matrix（NOT_EVALUATED） | L3 | `scripts/verify.py decision` → PASS | wired |
