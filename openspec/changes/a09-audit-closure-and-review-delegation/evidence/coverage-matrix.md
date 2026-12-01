# Coverage Matrix: a09-audit-closure-and-review-delegation

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-1 | signed/unsigned | 负：缺签名必须拒绝 | T-A09-DECISION | L3 | `python3 -m unittest tests.test_unified_decision` | passing |
| REQ-2 | challenge | 负：错误 challenge 必须拒绝 | T-A09-CHALLENGE | L2 | `python3 -m unittest tests.test_unified_decision` | planned |
| REQ-3 | archive | 负：归档哈希不符必须 FAIL | T-A09-ARCHIVE | L3 | `python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision` | passing |
| REQ-4 | review mode | 负：缺 delegation 必须拒绝 | T-A09-DELEGATION | L3 | `python3 scripts/verify.py reports` | planned |
| REQ-5 | overlay | 负：旧文件改动必须 FAIL | T-A09-OVERLAY | L3 | `sha256sum` 对账 | passing |
