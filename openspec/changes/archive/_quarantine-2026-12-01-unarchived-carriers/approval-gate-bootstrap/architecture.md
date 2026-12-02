# Architecture: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**Owner**: engineering-software-architect
**范围权威**: proposal.md / design.md

## 1. Context / Container（C4）

```text
[项目负责人] → [宿主 Agent 聊天] → [intent_gate.py bootstrap]
                                      ├→ [.flow/approval-profile.json]
                                      └→ [宿主提问工具 / CLI]
[后续 gate] → 读取 profile → [decisions.json]
```

## 2. 关键路径时序

- 成功：request → PENDING → 人类弹窗确认 → confirm+smoke → READY → gate request/decide。
- 失败：无 profile/非 READY/宿主变化/profile 篡改/身份验证失败 → BLOCKED。
- 降级：宿主无弹窗 → fallback；CI → BLOCKED。

## 3. 数据所有权与一致性边界

- `.flow/approval-profile.json` 由 bootstrap 写，gate 只读；`decisions.json` 只追加。
- profile 的 `profile_sha256` 绑定内容；身份 token 绑定 gate request 或 profile hash。
- 不写密钥；HMAC 密钥只在进程环境。

## 4. 失败模式与降级

| 失败 | 行为 |
|---|---|
| 无/损坏 profile | BLOCKED |
| host-popup 未 smoke | BLOCKED |
| reviewer=runner | BLOCKED |
| token 错签/过期/重放 | BLOCKED |
| 宿主变化 | BLOCKED，需 --force 重建 |
| CI/无人类 | BLOCKED |

## 5. 安全与可运维

- 默认 identity=none，`identity_verified=false`；强身份 opt-in。
- nonce 台账在项目 `.flow`，换输出目录不能重放。
- 可观测：profile/decisions/nonce 台账；回滚见 evidence/rollback-plan.md。
