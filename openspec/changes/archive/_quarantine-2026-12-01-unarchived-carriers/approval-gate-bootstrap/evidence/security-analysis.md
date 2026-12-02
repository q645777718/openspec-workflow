# Security Analysis

- 威胁：Agent 自批、伪造 reviewer、重放 token、篡改 profile、宿主误判。
- 控制：reviewer≠runner；profile_sha256 复算；HMAC/command 绑定 request/gate/decision；nonce 台账；密钥仅环境变量；失败关闭。
- 已知限制：`--smoke-ok` 与 reviewer 仍为调用方自述；强身份需 HMAC/OIDC/GitHub；无第二位评审人。
