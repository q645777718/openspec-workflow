# Test Results: approval-gate-bootstrap

## 汇总

- 命令: `python3 -m unittest discover -s tests -p 'test_*.py'`
- 时间: 2026-11-25
通过: 216
失败: 0
跳过: 0

- 命令: `python3 -m unittest tests.test_intent_gate tests.test_identity_verifier`
- 时间: 2026-11-25
通过: 25
失败: 0
跳过: 0

执行时间: 2026-11-25

## 目标测试

```text
python3 -m unittest tests.test_intent_gate tests.test_identity_verifier
Ran 25 tests in ~2.2s
OK
exit=0
```

## 全量测试

```text
python3 -m unittest discover -s tests -p 'test_*.py'
Ran 216 tests in ~10.1s
OK
exit=0
```

## 校验器

```text
python3 scripts/verify.py selftest
PASS; exit=0

python3 scripts/ext_selftest.py
ext_selftest: PASS; exit=0

python3 scripts/verify.py all
PASS=38 FAIL=0 SKIP=1; exit=0（仅 advisory 项）
```

## 负向样本

- 无 READY profile 的 gate request/decide → BLOCKED
- 未 smoke 的 bootstrap confirm → BLOCKED
- reviewer=runner → BLOCKED
- HMAC 错签/过期/重放/损坏 nonce 台账 → BLOCKED
- 宿主变化未 --force → BLOCKED
