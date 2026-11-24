# Test Results — topology-fault-derivation

## 汇总

| 项 | 值 |
|----|-----|
| 命令 | `python3 scripts/verify.py selftest`、`python3 scripts/verify.py commands`、`python3 scripts/verify.py revision` |
| 时间 | 2026-11-23T23:17+0800 |
| 通过 | 4 |
| 失败 | 0 |
| 跳过 | 0 |

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-FD-1 | pass | test | `python3 scripts/verify.py selftest` → 「删已触发 S1 → fault-derivation FAIL」抓住 |
| T-FD-2 | pass | test | `python3 scripts/verify.py selftest` → 「断言写线程刚好醒来 → fault-derivation FAIL」抓住 |
| T-FD-3 | pass | test | `python3 scripts/verify.py selftest` → 「§4″ 结论未抓住 → fault-derivation FAIL」抓住 |
| T-FD-4 | pass | test | `python3 scripts/verify.py commands` → 42/42；`python3 scripts/verify.py revision` → PASS |
