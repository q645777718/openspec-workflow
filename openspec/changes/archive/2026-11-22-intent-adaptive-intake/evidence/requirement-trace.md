# Requirement Trace (G3): intent-adaptive-intake

**Change**: `intent-adaptive-intake`
**相位**: G3（测试/证据已填）

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-PROFILE | `design.md` §2 QAS-1 / §3′ BL1 | T01, T02 | IA-R1-1 / G-IA-R1-1 / B-IA-R1-1 / T-INTAKE-01 | `evidence/probe.md` §intake；`evidence/coverage-matrix.md` | verified |
| REQ-TRACE | `design.md` §2 QAS-2 / §4 | T01, T02 | IA-R2-1 / G-IA-R2-1 / B-IA-R2-1 / T-TRACE-01 | `evidence/probe.md` §trace；`evidence/coverage-matrix.md` | verified |
| REQ-WIRE | `design.md` §7 | T02, T03 | IA-R3-1 / G-IA-R3-1 / B-IA-R3-1 / T-WIRE-01 | `evidence/probe.md` §commands/all | verified |
| REQ-AT00 | `design.md` §10 | T00, T04 | IA-R4-1 / G-IA-R4-1 / B-IA-R4-1 / T-AT00-01 | `evidence/probe.md` §selftest A-T00；`evidence/verify-selftest.txt` | verified |
| REQ-EXAMPLE | `design.md` §3′ BL5 | T04, T05 | IA-R5-1 / G-IA-R5-1 / B-IA-R5-1 / T-EX-01 | `evidence/coverage-matrix.md`；order-export 样例审阅记录于 probe | verified |
