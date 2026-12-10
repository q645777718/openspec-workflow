# Independent self-test report — acceptance-coverage-closure provenance fix

- Time (UTC): 2026-12-10T20:47:51Z
- Baseline (false-PASS HEAD): `08ac891a66f429d6e7b365d1ff38d17e9d1bfb7f`
- Fix tip (pre-bundle commit): `3ec82cf2eed959a5b100ff1aa9a391087dec7e49`
- Worktree: `/tmp/acc-closure-selftest-final` (detached; `.codegraph` rsynced)
- Bundle: `acceptance-coverage-closure-provenance-fix.bundle`
- Push: **not performed** (per request)

## Bundle verify

```
openspec/changes/acceptance-coverage-closure/evidence/acceptance-coverage-closure-provenance-fix.bundle is okay
The bundle contains this ref:
3ec82cf2eed959a5b100ff1aa9a391087dec7e49 HEAD
The bundle requires this ref:
08ac891a66f429d6e7b365d1ff38d17e9d1bfb7f 
The bundle uses this hash algorithm: sha1
```

## Bundle heads

```
3ec82cf2eed959a5b100ff1aa9a391087dec7e49 HEAD
```

## Commits in fix range

```
3ec82cf fix(workflow): restore G3 baseline after provenance-bound runs
7995da2 docs(workflow): include full provenance-fix commit range in bundle
b229cf7 docs(workflow): refresh provenance bundle through self-test commit
674fe93 docs(workflow): record provenance-fix self-test and git bundle
4af61a9 fix(workflow): make closure test-results match executed-evidence pattern
4887b0a fix(workflow): bind acceptance evidence to real CLI run logs
```


## Commands run

1. `python3 -m unittest tests.test_acceptance_coverage_closure -q` → OK (10)
2. `python3 scripts/acceptance_closure_accept.py` → PASS S1–S7
3. Formal S7: `flow_gate.py done --profile slim` → after G3 hash refresh, `status=PASS`, `acceptance-closure overall=pass` (11/11)

## Scenario results

| Scenario | Result |
|----------|--------|
| S1 | PASS |
| S2 | PASS (self-report → not_evaluated; bound log → pass) |
| S3 | PASS (crash/hand-fill rejected; CONFLICT in log → pass) |
| S4 | PASS (stitch → not_evaluated; same-run complete → pass) |
| S5 | PASS |
| S6 | PASS |
| S7 | PASS (missing blockers named; complete_rc=0) |

## Provenance checks covered

- Self-reported CLI assertions without `log_path` → `not_evaluated`
- Hand-filled `conflict_code` / success-with-code → cannot PASS boundary
- Cross-ticket stitch without continuous same-run proof → `not_evaluated`
- Bound fixture CLI runs under `evidence/runs/*.jsonl` required for CLI/boundary/chain

## Leftovers

1. clarify-dispatch-parity clean-clone requirement-ledger restore (item 1) — listed, not blocking
2. Host billing / native popup — NOT_EVALUATED
