# Test results — acceptance-coverage-closure (provenance fix)

Command:

```
PYTHONPATH=scripts python3 -m unittest tests.test_acceptance_coverage_closure -v
```

```
Ran 10 tests in 0.165s

OK
```

exit: 0

Command:

```
PYTHONPATH=scripts python3 scripts/acceptance_closure_accept.py
```

```
status=PASS scenarios=S1..S7
```

exit: 0

Bound runs: `evidence/runs/V-R*.jsonl` from `wf.closure_fixture_cli`.
