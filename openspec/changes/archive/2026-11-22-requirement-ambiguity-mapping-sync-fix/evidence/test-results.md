# Test Results: requirement-ambiguity-mapping-sync-fix

## 汇总

| 字段 | 值 |
|------|-----|
| 命令 | `python3 scripts/verify.py selftest` |
| 时间 | 2026-11-22T22:55+0800 |
| commit | nogit-local |
| 通过 | 6 |
| 失败 | 0 |
| 跳过 | 0 |
| 覆盖率 | N/A: 量具自证 |
| 变异分 | N/A: 手写负样本 |
| 属性用例数 | N/A |
| 证据路径 | evidence/verify-selftest.txt |

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-SF-01 | pass | test | evidence/syncfix/index-rg.txt |
| T-SF-02 | pass | test | evidence/syncfix/status-rg.txt |
| T-SF-03 | pass | test | evidence/syncfix/grade-rg.txt |
| T-SF-04 | pass | test | evidence/verify-selftest.txt（同类凑数） |
| T-SF-05 | pass | test | evidence/verify-selftest.txt（P0/坏例子） |
| T-SF-06 | pass | test | `rg -n "Mechanical checks" .../qc-report.md` |
