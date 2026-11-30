# Requirement ledger status: NOT_EVALUATED (no real human approval)

**Change**: `trusted-evidence-and-reuse-precision`
**Date**: 2026-12-01
**Status**: NOT_EVALUATED — not PASS

## 1. Why

This change declares `requirement_hardening: true`, so the requirement ledger requires:

1. a confirmed, signed requirement baseline;
2. an approved `requirement_scope` human decision bound to the baseline hash;
3. project-context evidence.

Items 1 and 3 can be produced mechanically, but item 2 requires a **real human decision**. No real host popup / user response was obtained for this change. A harness-created terminal decision was produced during verification and then deliberately removed: treating an agent-created approval as a real user approval is explicitly forbidden by the task constraints.

## 2. Current command output

```
$ python3 scripts/verify.py requirement-ledger --change trusted-evidence-and-reuse-precision
  ❌ requirement-ledger: FAIL
       opt-in 1
       trusted-evidence-and-reuse-precision: no confirmed requirement baseline
       trusted-evidence-and-reuse-precision: 缺项目知识证据（req_ctl context）
       trusted-evidence-and-reuse-precision: 基线决策未获批准
```

## 3. Impact

- `flow_gate.py phase` will block at `requirement-hardening` until a real user approves the scope baseline.
- The **three-defect acceptance** (reverse samples, positive samples, targeted tests, full regression) is independent of this and passes; see `evidence/test-results.md`, `evidence/reverse-samples.txt`, `evidence/positive-samples.txt`.
- This status is a process prerequisite, not a code defect; it must not be recorded as PASS.

## 4. Required action

1. Present the requirement scope (REQ-T1..T4 in `clarify.md`) to the human through the host-native decision channel.
2. Record the real response as a `requirement_scope` decision (not `agent-mediated`).
3. Run `req_ctl baseline --decision <real-decision-id> --confirmed-by <human> --require-independent --hmac-key-file <protected key>`.
4. Re-run `verify.py requirement-ledger` with the external key configured.
