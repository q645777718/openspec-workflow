# Execution Contract: acceptance-coverage-closure

**Change**: `acceptance-coverage-closure`
**Status**: implemented
**输入**: proposal/design/spec/acceptance-samples

## 票

| Title | What it delivers | 执行者 | Blocked by | Status | attempt | implementation notes | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| T01 引擎 | 标准加载/评估/缺口派发 | engineering-backend-architect | — | done | 1 | acceptance_closure.py | S1–S6 |
| T02 入口 | accept-coverage + done opt-in | engineering-backend-architect | T01 | done | 1 | flow_gate 接线 | S2/S7 |
| T03 校验 | acceptance-closure 子命令 | engineering-backend-architect | T02 | done | 1 | verify + 命令表 | commands PASS |
| T04 证据 | S1–S7 脚本与仓内证据 | testing-integration | T03 | done | 1 | acceptance_closure_accept.py | accept 退出 0 |
| T05 交付物 | proposal/tasks/VM/DoD | engineering-technical-writer | T04 | done | 1 | 形状齐备 | specs/completion |

## W0 — Walking Skeleton

W0 N/A — 无新集成骨架；S1–S7 夹具覆盖可行性。
