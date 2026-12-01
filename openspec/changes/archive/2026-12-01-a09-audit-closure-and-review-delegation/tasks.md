# Tasks: a09-audit-closure-and-review-delegation

> 任务 ID 与 `execution-contract.md` 一致（T-A09-1..5）；REQ 口径见 `requirement-trace.md`（签名基线 REQ-1/REQ-2）。

| Ticket | Deliverable | Owner | Blocked by | Status |
|---|---|---|---|---|
| T-A09-1 | decision store resign（校验→回填 challenge→重签→原子写→再 verify） | engineering-backend-architect | — | done |
| T-A09-2 | challenge 绑定（model/broker/store） | engineering-backend-architect | T-A09-1 | done |
| T-A09-3 | verify.py archive 归档校验 | engineering-frontend-developer | T-A09-1 | done |
| T-A09-4 | independent_review_delegation L3 + 报告字段 | engineering-code-reviewer | T-A09-3 | done |
| T-A09-5 | A09 overlay / supersession 对账 + 独立审查 | engineering-technical-writer | T-A09-3 | done |
