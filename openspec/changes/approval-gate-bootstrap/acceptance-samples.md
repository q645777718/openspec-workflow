# Acceptance Samples: approval-gate-bootstrap

**产出者**: testing-acceptance-author；**对抗者**: testing-acceptance-adversary

## positive

见主表正常路径。

## negative

见主表边界/异常路径。

| 判据 | 层 | VERIFY | 正常路径 | 边界/异常路径 |
|---|---|---|---|---|
| AS-BOOT-1 | L1 | `python3 -m unittest tests.test_intent_gate.GateTest.test_bootstrap_zcode_requires_popup_smoke_and_ready` | ZCode request → PENDING → confirm+smoke → READY | 未 smoke / reviewer=runner → BLOCKED |
| AS-BOOT-2 | L1 | `python3 -m unittest tests.test_intent_gate.GateTest.test_bootstrap_fallback_and_blocked` | Cursor fallback → READY, popup_verified=false | CI → BLOCKED |
| AS-BOOT-3 | L1 | `python3 -m unittest tests.test_intent_gate.GateTest.test_bootstrap_reuses_or_requires_force_on_host_change` | 同宿主重复 request → EXISTS | 宿主变化无 force → BLOCKED |
| AS-ID-1 | L2 | `python3 -m unittest tests.test_identity_verifier` | 有效 HMAC/command → verified=true | 错签/过期/重放/reviewer=runner → BLOCKED |
| AS-REUSE-1 | L2 | `python3 -m unittest tests.test_intent_gate` | READY profile 可被 gate 读取 | 缺 profile → 重新 bootstrap/停止 |

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|---|---|---|
| REQ-1 | AS-BOOT-1 | bootstrap request |
| REQ-2 | AS-BOOT-1 | 弹窗 smoke |
| REQ-3 | AS-BOOT-2 | fallback/blocked |
| REQ-4 | AS-ID-1 | 身份验证 |
| REQ-5 | AS-BOOT-3 / AS-REUSE-1 | 复用/失效 |

## Failure ↔ AS 映射

| 失败模式 | AS 判据 ID | 备注 |
|---|---|---|
| 弹窗未完成 | AS-BOOT-1 | BLOCKED |
| 宿主无弹窗 | AS-BOOT-2 | fallback |
| 身份签名/过期/重放 | AS-ID-1 | BLOCKED |
| profile 失效 | AS-BOOT-3 | 重新 bootstrap |

## seam × 边界类勾选

- 宿主探测：相对/未知标记 → fallback。
- 弹窗通道：拒绝/未 smoke → BLOCKED。
- 身份：错签/过期/重放 → BLOCKED。
- 持久化：profile 缺/宿主变 → 重建。
- 无跨进程/并发边界（串行门禁）。
