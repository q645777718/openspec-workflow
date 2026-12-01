# Requirement Trace: a09-audit-closure-and-review-delegation

> 签名基线 `evidence/requirement-baseline.json` 仅确认 **REQ-1、REQ-2**（HMAC 签名，`decision_id` 已绑定）。本表与之一致；A09-4/A09-5 为**衍生验证项**（非签名基线需求），支撑 REQ-1/REQ-2 的审查与对账，不另立签名 REQ。

## 0. 意图 → 需求映射

| INT-ID | 用户目标 | REQ-ID | 状态 | 证据 |
|--------|----------|--------|------|------|
| INT-1 | A09 可审计 | REQ-1, REQ-2 | mapped | `clarify.md` / `evidence/requirement-baseline.json` |

## 1. REQ 追溯（签名基线）

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 旧 decision store 可用外部 key 重签并验证 | design D1 | T-A09-1, T-A09-2 | A09-1, A09-2 | 决策域单测 `tests.test_unified_decision`（49 OK）；`decision_ctl verify` verified true | mapped |
| REQ-2 归档 change 有显式 verify 入口 | design D1/D2 | T-A09-3 | A09-3 | 归档校验 `verify.py archive` PASS；`tests.test_flow_integration`（20 OK） | mapped |

## 2. 衍生验证项（非签名基线；支撑 REQ-1 / REQ-2）

| 验证项 | 设计 | 任务 | 支撑的 REQ | 证据 |
|--------|------|------|-----------|------|
| A09-4 无记忆审核委派 | design D3 | T-A09-4 | REQ-1（证据审计闭合） | `verify.py reports` PASS；`evidence/a09-final-independent-review.md` |
| A09-5 overlay / supersession 对账 | design D2 | T-A09-5 | REQ-2（归档完整性） | `evidence/a09-supersession.{json,md}`；`verify.py archive` 对账 PASS |
