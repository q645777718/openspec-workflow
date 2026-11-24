# Architecture Fitness: requirement-ambiguity-mapping-sync-fix

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | 不改上游技能 | Non-Goals | `python3 scripts/verify.py skills` | 每次收口 |
| C2 | 分级唯一 | D1 | `rg -n "AM-R1-1.*advisory" openspec/specs/requirement-ambiguity-mapping/spec.md` | 每次收口 |
| C3 | copies 可复跑 | D3 | `python3 scripts/verify.py copies` | 每次收口 |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `rg -n "requirement-ambiguity-mapping" openspec/specs/INDEX.md` | 收口；命中 #19 | evidence/syncfix/index-rg.txt |
| QAS-2 | `rg -n "^status:" openspec/specs/requirement-ambiguity-mapping/spec.md` | synced | evidence/syncfix/status-rg.txt |
| QAS-3 | `python3 scripts/verify.py selftest` | 抓住三新样本 | evidence/verify-selftest.txt |
| QAS-4 | `python3 scripts/verify.py all --change requirement-ambiguity-mapping-sync-fix` | PASS | evidence/verify-all.txt |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由 |
|------|--------|--------------------------|----------|----------|
| S-Index | 是 | `rg -n "requirement-ambiguity-mapping" openspec/specs/INDEX.md` | PASS；命中同步记录与 #19；evidence/syncfix/index-rg.txt | — |
| S-BizXProc | 否 | — | — | N/A: 无跨进程业务 seam |

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新难回退 ADR |
