# Test Results: expert-context-governance

## 汇总

- 命令: `python3 -m unittest discover -s tests -p 'test_*.py'`
- 时间: 2026-11-30
通过: 294
失败: 0
跳过: 5

- 命令: `(cd runtime/cline && npm test)`
- 时间: 2026-11-30
通过: 24
失败: 0
跳过: 0

- 命令: `python3 -m unittest tests.test_context_governance -v`
- 时间: 2026-11-30
通过: 14
失败: 0
跳过: 0

执行时间: 2026-11-30

## 目标测试

```text
python3 -m unittest tests.test_context_governance -v
Ran 14 tests
OK
exit=0
```

## 全量测试

```text
python3 -m unittest discover -s tests -p 'test_*.py'
Ran 294 tests
OK (skipped=5)
exit=0
```

## Node 协议/worker

```text
(cd runtime/cline && npm test)
tests 24
pass 24
fail 0
exit=0
```

## 真实多 Agent E2E

```text
python3 scripts/context_governance_e2e.py --from-zcode deepseek --json
ok true
strategies ARTIFACT_ONLY / SESSION_RESUME / ARTIFACT_ONLY / FRESH_CONTEXT
decision_crossed_experts true
private_not_in_T02 true
decision_not_in_fresh_review true
private_not_in_fresh_review true
input_drift_rejected true
no_worker_after_drift true
exit=0
```
