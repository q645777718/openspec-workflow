# Independent self-test report — acceptance-coverage-closure provenance fix

- Time (UTC): 2026-12-10T20:43:27Z
- Baseline (false-PASS HEAD): `08ac891a66f429d6e7b365d1ff38d17e9d1bfb7f`
w4fe93f57dd0420721c22e438ab212b7a89efed`
- Worktree: `/tmp/acc-closure-selftest-final` (detached at fix; `.codegraph` rsynced — gitignored index)
- Bundle: `acceptance-coverage-closure-provenance-fix.bundle`
- Push: **not performed** (per request)

w4fe93 docs(workflow): record provenance-fix self-test and git bundle
4af61a9 fix(workflow): make closure test-results match executed-evidence pattern
4887b0a fix(workflow): bind acceptance evidence to real CLI run logs
```

## Bundle verify

```
/Users/amireux/Documents/project/openspec-workflow/openspec/changes/acceptance-coverage-closure/evidence/acceptance-coverage-closure-provenance-fix.bundle is okay
The bundle contains this ref:
4af61a9de2dbaaefdc750c97ad844b9fcca6a127 HEAD
The bundle requires this ref:
08ac891a66f429d6e7b365d1ff38d17e9d1bfb7f 
The bundle uses this hash algorithm: sha1
```

## Commands run in detached worktree

1. `PYTHONPATH=scripts python3 -m unittest tests.test_acceptance_coverage_closure -q` → OK (10)
2. `PYTHONPATH=scripts python3 scripts/acceptance_closure_accept.py` → PASS S1–S7
3. Formal entry for S7: `flow_gate.py done --profile slim` (missing C → blockers include C; filled → overall=pass, rc=0)

## Scenario results

| Scenario | Result |
|----------|--------|
| S1 | PASS |
| S2 | PASS |
| S3 | PASS |
| S4 | PASS |
| S5 | PASS |
| S6 | PASS |
| S7 | PASS (missing_rc=2, complete_rc=0) |

## Provenance checks covered

- Self-reported CLI assertions without `log_path` → `not_evaluated`
- Hand-filled `conflict_code` / success-with-code → cannot PASS boundary
- Cross-ticket stitch without continuous same-run proof → `not_evaluated`
- Bound fixture CLI runs under `evidence/runs/*.jsonl` required for CLI/boundary/chain

## Leftovers

1. clarify-dispatch-parity clean-clone requirement-ledger restore (item 1) — listed, not blocking
2. Host billing / native popup — NOT_EVALUATED
