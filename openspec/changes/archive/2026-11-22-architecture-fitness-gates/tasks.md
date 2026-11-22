# Tasks: architecture-fitness-gates

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 本轮要交付 | 适应度模板 + check_architecture_fitness + 接线 + selftest + evidence |
| 票数 / 主路径 | 5 张；T00→T01→T02→T03→T04 |
| 明确不做 | Change C；fatal 新 gate-id；未授权副本同步；vendor CodeGraph |

## 任务清单

- [x] T00 模板：architecture-fitness 四节；design §2/§4；review Architecture & Risk 引用纪律
- [x] T01 实现 `check_architecture_fitness` + 难回退 ADR advisory/strict；ADVISORY_CHECKS
- [x] T02 接线 WORKFLOW 命令表与检查项、AGENTS advisory、config G2/G3、ALL_CHECKS
- [x] T03 selftest 正负样本（人工对照 / Seam 双无 / ADR 缺节 / soft·strict）
- [x] T04 evidence 矩阵/probe/architecture；selftest/all/strict 实跑 FAIL=0
