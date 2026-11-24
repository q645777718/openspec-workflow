# Requirement Trace: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**用途**: REQ → 设计/任务/AS/测试/证据 追溯。G2 核对 REQ→设计/任务/AS；G3 核对 REQ→测试/证据（落点见下方）。

> **落点纪律（防 G2 drift）**：
> - G2 被审：`openspec/changes/acceptance-gap-closure/requirement-trace.md`
> - G3 被审：`openspec/changes/acceptance-gap-closure/evidence/requirement-trace.md`（Phase 3 更新测试/证据时只改 evidence 副本）

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|--------|----------|------|---------|------|------|
| REQ-1 | `design.md` §1/§7；ADR-0008 | T06 | AS-IBE-1 / `eval-intent-runner` | `eval/intent/` + `evidence/intent/runner.txt` | mapped |
| REQ-2 | `design.md` §5/§7 | T07 | AS-IBE-4 / `known-miss-retest` | `eval/intent/runs/known-miss-before-after.md` | mapped |
| REQ-3 | `design.md` §1/§4/§6；ADR-0007 | T01,T02,T05 | AS-JIE-1 / `java-order-service-tests` | `evidence/java/integration-tests.txt`、`restart-tests.txt` | mapped |
| REQ-4 | `design.md` §6/§14 | T03 | AS-JIE-3 / AS-JIE-4 | `evidence/java/integration-tests.txt`、`restart-tests.txt` | mapped |
| REQ-5 | `design.md` §1/§6 | W0,T01 | AS-JIE-5 / `distributed-trait-check` | `evidence/java/trait-check.md` | mapped |
| REQ-6 | `design.md` §7/§9 | T08 | AS-TER-1 / `claims-ledger-check` | `docs/examples/order-export/claims-ledger.md` | mapped |
| REQ-7 | `design.md` §2 | T09 | AS-OE-1 / `test_perf_100k_p95_under_30s` | `evidence/perf/` | mapped |
| REQ-8 | `design.md` §7；ADR-0009 | T10 | AS-TER-2 / `verify.py test-evidence` | `evidence/gates/test-evidence.txt` | mapped |
| REQ-9 | `design.md` §12/§14 | T10 | AS-AGC-1 / `acceptance-report` | `acceptance-report.md` | mapped |

> 状态 ∈ {open, mapped, verified, deferred, N/A}。N/A 须在证据列写理由。
