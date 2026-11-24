# Requirement Trace: topology-fault-derivation

**Change**: `topology-fault-derivation`
**用途**: REQ → 设计/任务/AS/测试/证据 追溯。G2 核对 REQ→设计/任务/AS；G3 核对 REQ→测试/证据。

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-FD-1 | design 候选 A / ADR-0001 | T01 | AS-FD-1 / T-FD-1 | evidence/fault/fault-derivation-out.txt | verified |
| REQ-FD-2 | design QAS-FD-2 | T02 | AS-FD-1 / T-FD-2 | evidence/fault/selftest-catch.txt | verified |
| REQ-FD-3 | design 架构决策 2 / ADR-0001 | T02 | AS-FD-2 / T-FD-3 | evidence/fault/selftest-catch.txt | verified |
| REQ-FD-4 | design 候选 A / ADR-0001 | T03 / T04 | AS-FD-3 / T-FD-4 | evidence/fault/commands-out.txt | verified |
