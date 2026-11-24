# Coverage Matrix: topology-fault-derivation

**Change**: `topology-fault-derivation`
**Owner**: testing-integration
**落点提示**: 本文件为活动 change 根覆盖矩阵；G3 证据副本见 `evidence/coverage-matrix.md`。

> 需求 ↔ 等价类/边界 ↔ 测试 ↔ 证据。状态：`planned` | `wired` | `passing` | `gap`。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-FD-1 | EQ-OK / EQ-MISS | 负: 删已触发 S1 行 | T-FD-1 | L1 | `python3 scripts/verify.py selftest` → 「删已触发 S1 → fault-derivation FAIL」 | passing |
| REQ-FD-2 | EQ-FLAKY | 负: 断言写「线程刚好醒来」 | T-FD-2 | L1 | `python3 scripts/verify.py selftest` → 「断言写线程刚好醒来 → fault-derivation FAIL」 | passing |
| REQ-FD-3 | EQ-NOT-CAUGHT | 负: 反向结论写「未抓住」 | T-FD-3 | L1 | `python3 scripts/verify.py selftest` → 「§4″ 结论未抓住 → fault-derivation FAIL」 | passing |
| REQ-FD-4 | EQ-WIRE / EQ-REV | 负: 命令表漏行或 revision 不一致 | T-FD-4 | L1 | `python3 scripts/verify.py commands` → 42/42；`python3 scripts/verify.py revision` → PASS | passing |
