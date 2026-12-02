# Coverage Matrix: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---|---|---|---|---|---|---|
| REQ-1 | 首次启动 | 负：缺 profile → BLOCKED | test_gate_requires_ready_profile | L1 | `python3 -m unittest tests.test_intent_gate` → OK | wired |
| REQ-2 | host-popup | 负：未 smoke / reviewer=runner → BLOCKED | test_bootstrap_zcode_requires_popup_smoke_and_ready | L1 | 同上 → BLOCKED | wired |
| REQ-3 | fallback/blocked | 负：CI 无人类 → BLOCKED | test_bootstrap_fallback_and_blocked | L1 | 同上 → OK | wired |
| REQ-4 | 身份验证 | 负：错签/过期/重放 → BLOCKED | test_wrong_signature_is_blocked | L1 | `python3 -m unittest tests.test_identity_verifier` → OK | wired |
| REQ-5 | profile 复用 | 负：篡改 profile → BLOCKED | test_profile_tamper_blocks | L2 | `python3 -m unittest tests.test_intent_gate` → OK | wired |
