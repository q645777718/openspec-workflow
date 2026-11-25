# Execution Contract: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**Status**: implemented
**Owner**: engineering-backend-architect（规则/脚本） + engineering-software-architect（契约）
**输入**: proposal.md、design.md、spec、acceptance-samples.md
**范围权威**: proposal.md
**Blocked by（change 级）**: 无
**HITL 载荷**: APPROVED（首次 bootstrap 弹窗确认）
**角色锁**: 本 change 已改 spec/design；若再改规约，需作废 G2 并重过 Phase 1。

## W0 走通骨架

- **Title**: bootstrap → approval-profile → gate 复用最小链路
- **What it delivers**: PENDING/READY profile 与 gate 读取失败关闭
- **Blocked by**: —
- **Status**: done
- **DoD 层**: L3（端到端测试）
- **AS refs**: AS-BOOT-1, AS-REUSE-1
- **Acceptance criteria**:
  - [x] 无 READY profile 时 gate 被拒绝
  - [x] READY profile 后 request/decide 可执行

## 票

| Title | What it delivers | 执行者 | Blocked by | Status | attempt | implementation notes | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| T01 宿主探测 + profile | `bootstrap request/status`；宿主矩阵；profile 模板 | engineering-backend-architect | — | done | 1 | 只写 PENDING；不自动 READY | AS-BOOT-1/2/3 |
| T02 弹窗确认 | `bootstrap confirm`；host-popup 必须 smoke；reviewer≠runner | engineering-backend-architect | T01 | done | 1 | 弹窗由 Agent 调用宿主工具 | AS-BOOT-1 |
| T03 身份验证 | hmac/command/oidc/github；过期/重放/绑定 | engineering-backend-architect | T02 | done | 1 | 密钥仅环境变量 | AS-ID-1 |
| T04 规则接线 + 复用 | AGENTS/WORKFLOW/glossary/templates/runtime skills；profile 复用 | engineering-software-architect | T03 | done | 1 | 规则先冻结，副本后同步 | AS-REUSE-1 + DoD |
