# Quarantine: unarchived carriers (2026-12-01)

Moved from `openspec/changes/` on 2026-12-01 after Cursor-compat acceptance
triage (user chose quarantine option 1).

## Why

These three directories were still **active** (`openspec/changes/<name>/`) but:

- Mainline already carries their code/rules (bootstrap profile, `wf/decision`,
  context assemble / FRESH_CONTEXT hardening).
- Later archived changes (`workflow-final-hardening-and-acceptance`,
  `a09-audit-closure-and-review-delegation`) treated the capabilities as
  **already built** and fixed defects on top.
- Their capability specs were **never synced** into `openspec/specs/` / INDEX.
- Gate ledgers / QC were incomplete or conflicting (return / blocked / same-ts
  pass rows) — **not** safe to fake-archive as pass.

## Contents

| Former active path | Notes |
|--------------------|-------|
| `approval-gate-bootstrap/` | Bootstrap approval-profile; QC last `return-to-phase-1` |
| `expert-context-governance/` | Context governance; yaml `aligned`, never archived |
| `unified-human-decision-orchestration/` | Decision plane; prerequisite of workflow-final; never archived |

## Authority

- **Not** active workpads. Do not resume these carriers for G0–G5.
- **Not** shared-spec authority (still absent from `openspec/specs/`).
- Runtime truth = mainline `AGENTS.md` / `WORKFLOW.md` / scripts + later
  archived changes' synced specs.
- Optional later hygiene: a dedicated sync-fix change to promote the three
  capability specs into `openspec/specs/` (option 2 from the triage).
