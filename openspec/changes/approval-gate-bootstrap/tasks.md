# Tasks: approval-gate-bootstrap

| Ticket | Blocked by | 状态 | AS refs | 备注 |
|---|---|---|---|---|
| T01 宿主探测 + profile | — | done | AS-BOOT-1/2/3 | `intent_gate.py bootstrap request/status` |
| T02 弹窗确认 | T01 | done | AS-BOOT-1 | host-popup 必须 `--smoke-ok`；reviewer≠runner |
| T03 身份验证 | T02 | done | AS-ID-1 | hmac/command；nonce/过期/绑定 |
| T04 规则接线 + 复用 | T03 | done | AS-REUSE-1 | AGENTS/WORKFLOW/glossary/templates/runtime skills |

串行执行；无并行派发。
