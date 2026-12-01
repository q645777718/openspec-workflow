# Execution Contract: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Status**: implemented
**输入**: proposal/design/spec/acceptance-samples

## 票

| Title | What it delivers | 执行者 | Blocked by | Status | attempt | implementation notes | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| T-A09-1 store resign | `decision_ctl resign`：校验 record_sha256、回填 challenge、重签、原子写、再 verify | engineering-backend-architect | — | done | 1 | `scripts/decision_ctl.py`；`scripts/wf/decision/store.py`（_sign/atomic_write）；`--dry-run` | A09-1：带 key `verify` verified true |
| T-A09-2 challenge binding | `DecisionResponse.challenge` + store.verify 绑定校验 | engineering-backend-architect | T-A09-1 | done | 1 | `wf/decision/model.py`、`broker.py`、`store.py` | A09-2：缺/错 challenge 拒绝 |
| T-A09-3 archive validation | `verify.py archive`：按 workpad 门禁行复算 G0–G5 baseline | engineering-frontend-developer | T-A09-1 | done | 1 | `scripts/verify.py` `check_archive` | A09-3：PASS |
| T-A09-4 delegated review | `independent_review_delegation` L3 授权 + 报告 delegated 字段 | engineering-code-reviewer | T-A09-3 | done | 1 | `templates/review-report.md`；`templates/decision-matrix.json` | A09-4：字段齐全且 identity true |
| T-A09-5 overlay/supersession | 旧归档产物按 G3/G5 基准复算、标历史；workpad 不入复算集 | engineering-technical-writer | T-A09-3 | done | 1 | `evidence/a09-supersession.{json,md}` | A09-5：`verify.py archive` 对旧 change PASS（G3/G5 基准一致） |

## 落地文件集（G3/G4 复算来源）

- `scripts/decision_ctl.py`
- `scripts/verify.py`
- `scripts/wf/decision/store.py`
- `scripts/wf/decision/model.py`
- `scripts/wf/decision/broker.py`
- `eval/intent/runner/identity_verifier.py`
- `templates/decision-matrix.json`
- `templates/qc-report.md`
- `templates/review-report.md`
- `tests/test_unified_decision.py`
- `tests/test_identity_verifier.py`
- `tests/test_flow_integration.py`
