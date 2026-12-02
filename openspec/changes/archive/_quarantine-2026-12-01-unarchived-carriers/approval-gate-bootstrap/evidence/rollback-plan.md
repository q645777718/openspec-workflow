# Rollback Plan

1. 删除 `.flow/approval-profile.json` 与 `.flow/identity-nonces.json`，重新 bootstrap。
2. 身份密钥泄露：轮换 `INTENT_GATE_HMAC_SECRET`，作废旧 token；已记录决定保留但标记需复核。
3. 规则回滚：恢复 AGENTS/WORKFLOW/glossary/templates/runtime-skills 上一版，重算 revision 并同步副本。
4. 已有 decisions.json 不删除；追加回滚说明。
