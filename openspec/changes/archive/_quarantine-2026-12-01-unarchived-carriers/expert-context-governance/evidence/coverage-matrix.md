# Coverage Matrix: expert-context-governance

**Change**: `expert-context-governance`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---|---|---|---|---|---|---|
| REQ-1 | 四策略 | 负：未知策略拒绝 | test_defaults_and_overrides | L1 | `python3 -m unittest tests.test_context_governance` → OK | wired |
| REQ-2 | 跨专家 handoff | 负：私有 session 不传递 | test_artifact_only_carries_decisions_but_no_session | L2 | 同上 → OK | wired |
| REQ-3 | 七字段完整 | 负：缺 decisions/basis 拒绝 | test_missing_decisions_rejected | L1 | 同上 → OK | wired |
| REQ-4 | FRESH 评审 | 负：FRESH 携带 session 拒绝 | test_fresh_context_excludes_handoff_and_rejects_session | L2 | 同上 → OK | wired |
| REQ-5 | 五项匹配 | 负：input hash 错配拒绝 | test_session_resume_valid_and_mismatch | L2 | 同上 + E2E → OK | wired |
| REQ-6 | 角色权限/预算 | 负：越权来源/必填超预算拒绝 | test_selective_context_and_unauthorized_source | L1 | 同上 → OK | wired |
| REQ-7 | provenance | 负：缺必填字段拒绝 | ControllerIntegrationTests.test_artifact_only_then_same_expert_session_resume | L2 | 同上 → OK | wired |
| REQ-8 | 污染/越权 | 负：污染标记/未授权读拒绝 | test_contamination_in_handoff_is_rejected | L2 | unittest + `npm test` → OK | wired |
| REQ-9 | 真实多 Agent | 负：私有标记出现在 T02/T03 则失败 | context_governance_e2e | L3 | `python3 scripts/context_governance_e2e.py` → PASS | wired |
| REQ-10 | 五项闭环 | 负：五项缺一不通过 | docs_ext_context_governance_five_item | L1 | docs/ext/context-governance.md §6 | wired |
