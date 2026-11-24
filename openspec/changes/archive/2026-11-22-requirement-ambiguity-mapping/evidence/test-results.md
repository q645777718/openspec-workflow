# Test Results: requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`

## 汇总

| 字段 | 值 |
|------|-----|
| 命令 | `python3 scripts/verify.py selftest` |
| 时间 | 2026-11-22T22:25+0800 |
| commit | nogit-local |
| 通过 | 7 |
| 失败 | 0 |
| 跳过 | 0 |
| 覆盖率 | N/A: 量具自证非行覆盖 |
| 变异分 | N/A: 手写负样本突变 |
| 属性用例数 | N/A: 无属性框架 |
| 证据路径 | evidence/verify-selftest.txt |

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-AM-01 | pass | test | selftest：删 §2′ → ambiguity-scan FAIL |
| T-AM-02 | pass | test | `python3 scripts/verify.py ambiguity-scan --strict --change requirement-ambiguity-mapping` → PASS |
| T-AM-03 | pass | test | `python3 scripts/verify.py ambiguity-scan --change requirement-ambiguity-mapping` → PASS |
| T-AM-04 | pass | test | selftest：来源=猜测 → clarify FAIL |
| T-AM-05 | pass | test | selftest：§7 少计数 → ambiguity-scan strict FAIL |
| T-AM-06 | pass | test | `python3 scripts/verify.py commands` → PASS 差集空 |
| T-AM-07 | pass | test | `rg -n "见 clarify §2′" templates/proposal.md` → 命中 |
