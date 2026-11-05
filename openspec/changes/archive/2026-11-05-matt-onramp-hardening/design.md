# Design: matt-onramp-hardening

## Decisions

1. **Architecture path is the focus** — expand independent-flow steps ①–⑦ with grilling loop, ADR conflict rule, DESIGN-IT-TWICE trigger, DEEPENING-mandatory Phase 1 brief; keep default scope = hot spots.
2. **Wayfinder / Triage** become WORKFLOW independent flows; route rows added in AGENTS.
3. **Session boundaries** imported as WORKFLOW section (from ask-matt PHASE-BOUNDARIES ideas); handoff≠workpad table is normative.
4. **Skill increment** — embed retro, pr, triage, wizard, implement-spec; count 24 upstream + 5 OpenSpec = 29; allowlist/spec/invariants updated together.
5. **implement-spec** remains non-default with three hard constraints (pass-state, no self-verified, default still serial WIP=1).
6. **wizard** mounts on blocked brief item ③ when human-only steps exist.

## Revisit Triggers

- Full refresh of the original 19 skill bodies from zh-CN (deferred to avoid noise)
- Promoting implement-spec to a supported parallel mode with automated WIP accounting
- Embedding software-factory when that skill leaves in-progress
