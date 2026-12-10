# Execution Contract: clarify-dispatch-parity

**Change**: `clarify-dispatch-parity`
**Status**: designed
**输入**: proposal/design/spec/acceptance-samples
**WIP**: 1
**owner**: engineering-backend-architect

## 票

| Title | What it delivers | 执行者 | Blocked by | Status | attempt | implementation notes | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| T01 集合边界 | consistency 分判 | engineering-backend-architect | — | done | 1 | selective inheritance | V-R1-1/2 |
| T02 单票隔离 | ticket-accept scoped | engineering-backend-architect | T01 | done | 1 | ticket_id filter | V-R2-1 |
| T03 PASS 覆写 | 标记诚实 | engineering-backend-architect | T02 | done | 1 | overwrite marker | V-R3-1 |
| T04 正式入口链 | phase implement rc=0 | engineering-backend-architect | T03 | done | 1 | parity_chain_fixture | V-R4-1 |
| T05 交付物 | proposal/tasks/VM/DoD | engineering-technical-writer | T04 | done | 1 | 形状齐备 | specs/completion |

## W0 — Walking Skeleton

W0 N/A — 无跨进程/新基础设施；仓内门禁语义收口，由专项测试与 accept 夹具自证。
**DoD 层**: N/A
