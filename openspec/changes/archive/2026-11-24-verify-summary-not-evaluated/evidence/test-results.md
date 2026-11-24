# Test Results: verify-summary-not-evaluated

## 汇总

命令: `python3 scripts/verify.py selftest`
时间: 2026-11-24T12:20+0800
通过: 8
失败: 0
跳过: 0

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-TRI-01 | pass | test | `python3 scripts/verify.py selftest` 输出「分组三态（空组/全 SKIP/FAIL 优先）+ JSON 对齐」（5 个夹具，含全 SKIP；并断言单检查 scoped 退出码） |
| T-NEV-01 | pass | test | `python3 scripts/verify.py all` 输出「业务门禁通过」: NOT EVALUATED，退出 2 |
| T-EXIT-01 | pass | test | selftest 业务 FAIL 夹具断言 rc=1 且业务段 fail |
| T-JSON-01 | pass | test | `python3 scripts/verify.py all --json` 的 overall 与 segments 与文本一致 |
| T-SELF-01 | pass | test | `python3 scripts/mutation-verify-summary.py` → MUTATION CAUGHT |
| T-DOC-01 | pass | test | `rg -n "NOT EVALUATED" AGENTS.md WORKFLOW.md docs/glossary.md README.md` 四份命中 |
| T-COPY-01 | pass | test | `python3 scripts/verify.py revision` / `copies` 均 PASS |
| T-GUARD-01 | pass | test | `python3 scripts/verify.py commands` → 42/42 |
