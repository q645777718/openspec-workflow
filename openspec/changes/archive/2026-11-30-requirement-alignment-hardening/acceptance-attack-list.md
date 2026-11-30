# Acceptance Attack List

| ID | 攻击 | 预期 |
|---|---|---|
| AT-1 | 手写 confirmed=true | G0 拒绝 |
| AT-2 | 跳过 G0 直接 Phase 3 | 门禁拒绝 |
| AT-3 | 旧版本确认 | 哈希不匹配拒绝 |
| AT-4 | 未处理对抗阻塞项 | G0 不成立 |
| AT-5 | 恢复入口绕过 | 重新校验拒绝 |
