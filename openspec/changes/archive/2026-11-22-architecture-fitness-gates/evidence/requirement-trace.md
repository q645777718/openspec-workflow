# Requirement Trace (G3): architecture-fitness-gates

**Change**: `architecture-fitness-gates`  
**相位**: G3（测试/证据已填）

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-FIT | `design.md` §2 QAS-1 / §3′ BL1；`architecture-fitness.md` §2 | T00, T01, T03 | AF-R1-1 / G-AF-R1-1 / B-AF-R1-1 / T-FIT-01 | `evidence/probe.md`；`evidence/verify-selftest.txt`；`evidence/coverage-matrix.md` | verified |
| REQ-SEAM | `design.md` §4 / §6；`architecture-fitness.md` §3 | T01, T03 | AF-R2-1 / G-AF-R2-1 / B-AF-R2-1 | `evidence/architecture/fitness-snapshot.md` §3；selftest Seam 负样本 | verified |
| REQ-ADR | `design.md` §5；`architecture-fitness.md` §4；ADR-0005/0006 | T01, T03 | AF-R3-1 / G-AF-R3-1 / B-AF-R3-1 | `evidence/architecture/fitness-snapshot.md` §4 | verified |
| REQ-WIRE | `design.md` §2 QAS-4/5 / §7 / §12 | T01, T02, T03 | AF-R4-1 / G-AF-R4-1 / B-AF-R4-1 / T-WIRE | `evidence/probe.md`；`evidence/verify-runs.txt` commands | verified |
| REQ-TPL | `design.md` §4 S-Review；proposal §2 | T00, T04 | AF-R5-1 / G-AF-R5-1 / B-AF-R5-1 | `templates/architecture-fitness.md`；`evidence/coverage-matrix.md` | verified |
