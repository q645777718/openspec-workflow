# 人工审批请求

- request_id: `gate-eda5ce6e6811`
- runner: `zcode-agent (sandbox session 2026-11-25)`
- overall: **EVALUATED**

| Gate | 当前状态 | 可 approve？ | 前置条件 / 原因 |
|------|----------|--------------|------------------|
| run | RUN_COMPLETE | YES | run.status == RUN_COMPLETE；9/9 条有效输出 |
| labels | LABELS_APPROVED | NO | 提供逐条 review.json 且 import-labels dry-run 通过；标签已批准 |
| scoring | SCORING_COMPLETE | YES | 独立盲评导入完成（SCORING_COMPLETE）；覆盖 9/9 |
| final | EVALUATED | YES | overall == EVALUATED；全部前置条件成立 |

## 如何决定（由人类执行）

```bash
python3 eval/intent/runner/intent_gate.py decide \
  --request docs/testing/evidence/intent-eval-hardening/gate-final/gate-request.json --gate <run|labels|scoring|final> \
  --decision <approve|reject> --reviewer '<human-id>' \
  --reason '<理由>' --out docs/testing/evidence/intent-eval-hardening/gate-final
```

Agent 不会代填 reviewer，也不会代替你 approve/reject。
