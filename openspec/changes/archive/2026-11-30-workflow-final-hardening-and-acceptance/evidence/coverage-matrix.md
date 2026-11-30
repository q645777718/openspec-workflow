# 覆盖矩阵

| 需求 ID | 等价类 | 边界类 | 测试 ID | 层级 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| REQ-FH01 | EC-3 | 越界与超限 | T-COST | L2 | cost-governance-results.json | passing |
| REQ-FH02 | EC-1/EC-2 | 空与缺失 | T-VERIFY | L2 | negative-test-results.json | passing |
| REQ-FH03 | EC-7 | 边界值 | T-CAP | L2 | mandatory-gate-results.json | passing |
| REQ-FH04 | EC-5 | 非法与畸形 | T-REUSE | L1 | reuse-verification-results.json | passing |
| REQ-FH05 | EC-6 | 非法与畸形 | T-SEARCH | L1 | reuse-verification-results.json | passing |
| REQ-FH06 | EC-7 | 越界与超限 | T-REQ | L2 | mandatory-gate-results.json | passing |
| REQ-FH07 | EC-8 | 重复与乱序 | T-DECISION | L2 | host-interaction-results.json | passing |
| REQ-FH08 | EC-9 | 清洁上下文 | T-CTX | L1 | context-isolation-results.json | passing |
| REQ-FH12 | EC-10 | 重复与乱序 | T-FAULT | L3 | fault-recovery-results.json | passing |
| REQ-FH13 | — | 量级阶梯 | T-REG | L3 | regression-results.json | passing |
