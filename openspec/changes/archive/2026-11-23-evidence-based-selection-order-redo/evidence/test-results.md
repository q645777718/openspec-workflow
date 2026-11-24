# Test Results

## 汇总

| 字段 | 值 |
|------|----|
| 命令 | `python3 scripts/verify.py selftest` |
| 时间 | 2026-11-23T08:30+0800 |
| 通过 | 见 selftest 绿行（含 selection-order 三坏样本） |
| 失败 | 0 |
| 跳过 | 0 |

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-SO-01 | pass | test | selftest 删 §0 |
| T-EXT-01 | pass | test | selftest ③ 无改变 |
| T-LOC-01 | pass | test | selftest 纯外部 → selection |
| T-WIRE-01 | pass | test | commands 41/41 |
