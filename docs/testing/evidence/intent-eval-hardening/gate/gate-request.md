# 人工审批请求

- request_id: `gate-c29c33e38423`
- runner: `zcode-agent (sandbox session 2026-11-25)`
- overall: **NOT EVALUATED**

| Gate | 当前状态 | 可 approve？ | 前置条件 / 原因 |
|------|----------|--------------|------------------|
| run | RUN_COMPLETE | YES | run.status == RUN_COMPLETE；9/9 条有效输出 |
| labels | LABELS_NOT_APPROVED | NO | 提供逐条 review.json 且 import-labels dry-run 通过；需要真实独立审核人的 review.json；不能仅凭本门禁批准 |
| scoring | SCORING_PARTIAL | NO | 独立盲评导入完成（SCORING_COMPLETE）；只有确定性 rubric 诊断，缺覆盖全部案例的独立评分来源 |
| final | NOT EVALUATED | NO | overall == EVALUATED；标签未批准（LABELS_NOT_APPROVED）；独立评分未完成（SCORING_PARTIAL）：只有确定性 rubric 诊断，缺覆盖全部案例的独立评分来源；独立评分未验证（INDEPENDENT_SCORING_NOT_VERIFIED） |

## 如何决定（由人类执行）

```bash
python3 eval/intent/runner/intent_gate.py decide \
  --request docs/testing/evidence/intent-eval-hardening/gate/gate-request.json --gate <run|labels|scoring|final> \
  --decision <approve|reject> --reviewer '<human-id>' \
  --reason '<理由>' --out docs/testing/evidence/intent-eval-hardening/gate
```

Agent 不会代填 reviewer，也不会代替你 approve/reject。
