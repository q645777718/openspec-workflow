# Acceptance Attack List: approval-gate-bootstrap

**产出者**: testing-acceptance-adversary

| 攻击 ID | 描述 | 严重度 | 依据 | 关闭动作 |
|---|---|---|---|---|
| ATK-1 | Agent 自己 confirm 并填 reviewer | high | INV-2 | reviewer=runner 测试（AS-BOOT-1） |
| ATK-2 | 无弹窗却写 popup_verified=true | high | INV-2/5 | 未 smoke → BLOCKED（AS-BOOT-1） |
| ATK-3 | 重放旧身份 token | high | INV-3 | nonce 台账（AS-ID-1） |
| ATK-4 | 宿主变化后沿用旧 profile | high | INV-4 | 宿主不一致 → BLOCKED，需 force |
| ATK-5 | 把 fallback 说成弹窗已通过 | high | INV-5 | profile.popup_verified=false + 测试 |
| ATK-6 | 记录密钥/令牌到 profile | high | INV-3 | 仅记录 identity 元数据；AS-ID-1 断言 profile 不含密钥 |
