# Architecture Fitness: requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`

## 1. 架构约束

| ID | 约束 | 决策 | 检查命令 | 频率 |
|----|------|------|----------|------|
| C1 | 不改上游技能 | Non-Goals | `python3 scripts/verify.py skills` | 每次收口 |
| C2 | 新语义先 advisory | D3 | `rg -n "ambiguity-scan" AGENTS.md WORKFLOW.md` | 每次接线 |
| C3 | 单一权威 | 规则纪律 | `python3 scripts/verify.py commands` | 每次收口 |

## 2. 高优 QAS fitness

| QAS | 命令 | 阈值 | 证据 |
|-----|------|------|------|
| QAS-1 | `python3 scripts/verify.py ambiguity-scan --strict --change requirement-ambiguity-mapping` | 每次 G3；断言 PASS | evidence/ambiguity/scan-strict.txt |
| QAS-2 | `python3 scripts/verify.py clarify --change requirement-ambiguity-mapping` | 每次 G0 | evidence/ambiguity/clarify-out.txt |
| QAS-3 | `python3 scripts/verify.py selftest` | 每次收口 | evidence/verify-selftest.txt |

## 3. Seam 影响面

| Seam | 触及？ | 命令 / 兜底 | 输出摘要 | N/A 理由 |
|------|--------|-------------|----------|----------|
| S-Clarify | 是 | `python3 scripts/verify.py ambiguity-scan --change requirement-ambiguity-mapping` | PASS；见 evidence/ambiguity/scan-out.txt | — |
| S-Wire | 是 | `rg -n "ambiguity-scan" AGENTS.md WORKFLOW.md scripts/verify.py` | advisory/命令表/实现命中；evidence/ambiguity/wire-rg.txt | — |

外查触发依据 → selection-matrix §0 ③：本 change selection 整表 N/A（无基础设施选型）。

## 4. ADR

无新难回退 ADR（规程量具变更）。
