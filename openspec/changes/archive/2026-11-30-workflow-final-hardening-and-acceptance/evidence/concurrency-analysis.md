# 并发分析

| 场景 | 机制 | 断言 | 证据 |
|------|------|------|------|
| 并发预算预留 | fcntl 文件锁 + 重新加载 | committed+reserved ≤ budget | `test_concurrent_reserve_cannot_exceed_budget` |
| 重复 Usage | 幂等键 committed_keys | 同键只记一次 | `test_duplicate_usage_is_idempotent` |
| 恢复重放 | 同键 commit 返回既有条目 | 不双记账 | 同上 |
| 并发 verify | 只读，不加锁 | 结果一致 | `AuditEvidenceTests` |
