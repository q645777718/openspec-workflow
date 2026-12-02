# Open Questions: approval-gate-bootstrap

无阻塞问题。

已裁决：

- OQ-1 身份默认策略：`none`，即 `identity_verified=false`；强身份为 opt-in（hmac/command/oidc/github）。
- OQ-2 非支持宿主：fallback（gate-request + chat/CLI），不假设弹窗。
- OQ-3 CI：`BLOCKED`，不自动批准。
- OQ-4 首次启动是否强制 smoke：是；只在 `host-popup` 模式执行，fallback 记录“未验证”并继续。
