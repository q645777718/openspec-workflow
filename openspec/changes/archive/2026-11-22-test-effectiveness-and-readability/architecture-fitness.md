# Architecture Fitness: test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | 仅 Python 标准库 | D 硬约束 | `python3 -m py_compile scripts/verify.py` | 每次 T01/T02 |
| C2 | 新语义先 advisory | D1 | `rg -n "test-evidence|quality-metrics" AGENTS.md WORKFLOW.md` | 每次接线 |
| C3 | 禁假证据占位 | D4 | `python3 scripts/verify.py coverage --change test-effectiveness-and-readability` | 每次收口 |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `python3 scripts/verify.py test-evidence --strict --change test-effectiveness-and-readability` | 每次 G3；断言 PASS | evidence/quality/te-out.txt |
| QAS-2 | `python3 scripts/verify.py quality-metrics --strict --change test-effectiveness-and-readability` | 每次 G3；断言 PASS | evidence/quality/qm-out.txt |
| QAS-3 | `python3 scripts/verify.py coverage --change test-effectiveness-and-readability` | 每次 G3 | evidence/quality/cov-out.txt |
| QAS-4 | `python3 scripts/verify.py commands` | 每次 PR；差集空 | evidence/quality/commands-out.txt |
| QAS-5 | `python3 scripts/verify.py selftest` | 每次收口 | evidence/verify-selftest.txt |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由 |
|------|--------|--------------------------|----------|----------|
| S-Cli | 是 | `python3 scripts/verify.py architecture --change test-effectiveness-and-readability` | PASS；见 evidence/quality/architecture-out.txt | — |
| S-Tpl | 是 | `rg -n "test-results|quality-metrics" templates/evidence templates/review-report.md templates/test-strategy.md` | 命中模板节；evidence/quality/tpl-rg.txt | — |
| S-Wire | 是 | `rg -n "test-evidence|quality-metrics" AGENTS.md WORKFLOW.md openspec/config.yaml` | advisory/命令表命中；evidence/quality/wire-rg.txt | — |
| S-BizXProc | 否 | — | — | N/A: 无跨进程业务 seam；仅校验器/模板量具 |

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新难回退 ADR |
