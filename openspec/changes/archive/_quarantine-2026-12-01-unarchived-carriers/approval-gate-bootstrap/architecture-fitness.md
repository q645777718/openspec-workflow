# Architecture Fitness: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。
**分级**: 默认 advisory；`verify.py architecture-fitness --strict` 升 FAIL。

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|---|---|---|---|---|
| C1 | 无 READY profile 不得 gate | R5 | `python3 -m unittest tests.test_intent_gate.GateTest.test_gate_requires_ready_profile` | 每次变更 |
| C2 | 身份验证失败关闭 | R4 | `python3 -m unittest tests.test_identity_verifier` | 每次变更 |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|---|---|---|---|
| QAS-1 | `python3 -m unittest tests.test_intent_gate` | 每次提交；断言 16 tests OK | evidence/test-results.md |
| QAS-2 | `python3 -m unittest tests.test_identity_verifier` | 每次提交；断言 9 tests OK | evidence/test-results.md |
| QAS-3 | `python3 scripts/verify.py revision` | 每次规则变更；断言 PASS | evidence/test-results.md |

## 3. Seam 影响面

| Seam | 触发？ | 命令 | 输出摘要 | N/A 理由 |
|---|---|---|---|---|
| 宿主探测 | 是 | `python3 eval/intent/runner/intent_gate.py host` | evidence/ 输出 host/popup/mode | 无 |
| gate profile 读取 | 是 | `python3 -m unittest tests.test_intent_gate` | evidence/test-results.md：无 READY profile → BLOCKED | 无 |
| 身份验证 | 是 | `python3 -m unittest tests.test_identity_verifier` | evidence/test-results.md：错签/重放 → BLOCKED | 无 |
