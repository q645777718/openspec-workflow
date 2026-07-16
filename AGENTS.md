# Device Backend — Multi-Agent Pipeline

This project uses an **enhanced OpenSpec workflow** that integrates Matt Pocock's engineering skills into the standard OpenSpec pipeline.

---

## Pipeline Overview

```
┌──────────────────────────────────────────────────────────────────────────┐
│                      Enhanced Multi-Agent Pipeline                       │
│                                                                          │
│  Phase 0: Alignment                                                      │
│  Agent: general-purpose                                                  │
│  Skills: grill-with-docs + domain-modeling                               │
│  Output: CONTEXT.md + ADRs                                                │
│  ↓                                                                       │
│  Phase 1: Design & Spec                                                  │
│  Agent: architect-agent                                                  │
│  Skills: need-explorer + spec-writer + codebase-design + contract-builder│
│  Output: openspec/changes/{name}/specs/ + execution-contract             │
│  ↓                                                                       │
│  Phase 2: Plan QC                                                        │
│  Agent: plan-qc-agent                                                    │
│  Skills: plan-qc                                                         │
│  Output: QC report (pass/fail)                                           │
│  ↓                                                                       │
│  Phase 3: Implementation                                                 │
│  Agent: senior-engineer                                                  │
│  Skills: tdd + build-executor                                            │
│  Output: implementation code + tests                                     │
│  ↓                                                                       │
│  Phase 4: Code Review                                                    │
│  Agent: senior-test-engineer                                             │
│  Skills: code-review + diagnosing-bugs (if needed)                       │
│  Output: review report (pass/fail → archive or rework)                   │
│  ↓                                                                       │
│  Phase 5: Archive & Sync                                                 │
│  Agent: general-purpose                                                  │
│  Skills: openspec-archive-change + openspec-sync-specs                   │
│  Output: change moved to archive/, specs synced                          │
└──────────────────────────────────────────────────────────────────────────┘

Independent (not bound to pipeline):
  improve-codebase-architecture  → general-purpose agent, run periodically
```

---

## Phase Details

### Phase 0: Alignment

**Trigger:** New change request arrives.

**Agent:** `general-purpose`

**Steps:**
1. Load `grill-with-docs` skill
2. Interview user one question at a time (grilling protocol)
3. Sharpen fuzzy terms → update `CONTEXT.md` inline
4. Identify hard-to-reverse decisions → offer ADR in `docs/adr/`
5. Run `domain-modeling` to stress-test terminology with concrete scenarios
6. Confirm user has reached shared understanding before proceeding

**Entry criteria:** Raw idea or change request exists.

**Exit criteria:**
- [ ] CONTEXT.md updated with new/resolved terms
- [ ] ADRs written for hard-to-reverse decisions (if any)
- [ ] User confirmed shared understanding

**Output passes to:** Phase 1 (architect-agent)

---

### Phase 1: Design & Spec

**Trigger:** Phase 0 complete (aligned requirements).

**Agent:** `architect-agent`

**Steps:**
1. `need-explorer` — analyze requirements against existing codebase and spec
2. `codebase-design` — design module interfaces:
   - Determine seams (where interface lives)
   - Apply deletion test (verify module depth)
   - Design for testability (accept deps, return results, small surface)
   - Record design decisions in spec
3. `spec-writer` — write spec in `openspec/changes/{name}/specs/`
4. `contract-builder` — produce execution contract

**Entry criteria:** Aligned requirements + CONTEXT.md + ADRs.

**Exit criteria:**
- [ ] Spec written to `openspec/changes/{name}/specs/`
- [ ] Module interfaces designed (seams identified)
- [ ] Execution contract produced
- [ ] Uses CONTEXT.md vocabulary throughout

**Output passes to:** Phase 2 (plan-qc-agent)

---

### Phase 2: Plan QC

**Trigger:** Spec + contract ready.

**Agent:** `plan-qc-agent`

**Steps:**
1. Load `plan-qc` skill
2. Review spec quality (completeness, consistency, testability)
3. Review contract quality (seams correct, scope appropriate)
4. Verify spec vocabulary matches CONTEXT.md
5. Verify design decisions don't contradict existing ADRs

**Entry criteria:** Spec + contract from Phase 1.

**Exit criteria:**
- [ ] QC report produced
- [ ] If pass → proceed to Phase 3
- [ ] If fail → return to Phase 1 with findings

**Output passes to:** Phase 3 (senior-engineer) if pass.

---

### Phase 3: Implementation

**Trigger:** QC pass.

**Agent:** `senior-engineer`

**Steps:**
1. Load `tdd` skill — seam-first approach:
   - Confirm seam location (as designed in Phase 1)
   - Write failing test first (red)
   - Write minimal code to pass (green)
   - One vertical slice at a time (NOT horizontal slicing)
   - No circular assertions (expect(add(a,b)).toBe(a+b))
   - Test through the seam (public interface), not internals
2. `build-executor` — integrate and build
3. Run typechecking regularly, full test suite at end
4. Commit to current branch

**Entry criteria:** Approved contract from Phase 2.

**Exit criteria:**
- [ ] All tests pass (green)
- [ ] Tests verify external behavior through the seam
- [ ] No test pollution (implementation-coupled, tautological, horizontal)
- [ ] Code committed

**Output passes to:** Phase 4 (senior-test-engineer)

---

### Phase 4: Code Review

**Trigger:** Implementation committed.

**Agent:** `senior-test-engineer`

**Steps:**
1. Load `code-review` skill — dual-axis parallel review:
   - **Standards axis** (sub-agent):
     - Check against project coding standards
     - Run 12 Fowler smell baseline (Mysterious Name, Feature Envy, etc.)
     - File-level findings
   - **Spec axis** (sub-agent):
     - Check spec compliance (does the code do what spec says?)
     - Detect scope creep (code that does things spec didn't ask for)
     - Detect wrong implementations (spec says X, code does Y)
   - Present both reports side by side — do NOT merge axes
2. If bugs found: run `diagnosing-bugs` skill:
   - Phase 1: Build feedback loop (pass/fail signal)
   - Phase 2: Reproduce + minimise
   - Phase 3: 3-5 falsifiable hypotheses
   - Phase 4: Instrument & verify
   - Phase 5: Fix + regression test at correct seam
   - Phase 6: Cleanup + post-mortem

**Entry criteria:** Committed implementation from Phase 3.

**Exit criteria:**
- [ ] Code review report produced (Standards + Spec axes)
- [ ] All critical findings resolved
- [ ] If bugs → regression tests added at correct seam
- [ ] If pass → proceed to Phase 5
- [ ] If fail → return to Phase 3 with findings

**Output passes to:** Phase 5 (general-purpose for archive/sync)

---

### Phase 5: Archive & Sync

**Trigger:** Code review pass.

**Agent:** `general-purpose`

**Steps:**
1. Load `openspec-archive-change` skill — move change from `changes/{name}/` to `changes/archive/{name}/`
2. Load `openspec-sync-specs` skill — sync local specs with remote
3. Load `release-archivist` skill — final release artifacts

**Entry criteria:** Approved code review from Phase 4.

**Exit criteria:**
- [ ] Change archived to `changes/archive/`
- [ ] Specs synced with remote
- [ ] Release artifacts generated

---

## Independent Skills (not bound to pipeline)

### Architecture Health Check

**Trigger:** Periodic (weekly / before major release) or manual.

**Agent:** `general-purpose`

**Skill:** `improve-codebase-architecture`

**Steps:**
1. Scan codebase hot spots (via `git log --oneline`)
2. Explore organically for shallow modules, poor locality, hard-to-test code
3. Generate HTML report with before/after visualizations
4. Present candidates with recommendation strength
5. User picks one → run grilling + domain-modeling to refine
6. Output becomes a new change proposal → enters Phase 0

### Debugging

**Trigger:** Bug found in production or during development (not scoped to pipeline phase).

**Agent:** `senior-test-engineer` or `general-purpose`

**Skill:** `diagnosing-bugs`

**Process:** Follow 6-phase cycle (build feedback loop → reproduce → hypothesise → instrument → fix → cleanup). The post-mortem may feed into `/improve-codebase-architecture` if the root cause is a missing seam.

---

## Routing Rules

| Situation | Route to |
|-----------|----------|
| New idea / change request | Phase 0 (alignment) |
| Aligned requirements | Phase 1 (design & spec) |
| Spec + contract ready | Phase 2 (plan QC) |
| QC approved | Phase 3 (implementation via TDD) |
| Code committed | Phase 4 (code review) |
| Review passed | Phase 5 (archive & sync) |
| Bug during dev | diagnosing-bugs (any agent) |
| Architecture debt | improve-codebase-architecture |
| Spec out of sync | opsx-sync directly |

---

## Agent Skills Reference

### Installed Skills

| Skill | Type | Purpose |
|-------|------|---------|
| `grill-with-docs` | User-invoked | Alignment + docs (CONTEXT.md + ADR) |
| `domain-modeling` | Model-invoked | Sharpen domain language inline |
| `codebase-design` | Model-invoked | Deep module vocabulary + design |
| `tdd` | Model-invoked | Test-driven development discipline |
| `code-review` | User-invoked | Dual-axis (Standards + Spec) review |
| `diagnosing-bugs` | Model-invoked | 6-phase structured debugging |
| `improve-codebase-architecture` | User-invoked | Architecture health scanning |
| `ask-matt` | User-invoked | Router — ask which skill fits |
| `implement` | User-invoked | Orchestrate implementation flow |
| `to-spec` | User-invoked | Synthesize conversation into spec |
| `to-tickets` | User-invoked | Break spec into tracer-bullet tickets |
| `handoff` | User-invoked | Compact conversation across sessions |
| `prototype` | Model-invoked | Throwaway code to answer design questions |
| `research` | Model-invoked | Background research against primary sources |
| `grilling` | Model-invoked | The interview primitive (used by grill-with-docs) |
| `triage` | User-invoked | Issue state machine management |
| `wayfinder` | User-invoked | Multi-session work planning |

### OpenSpec Commands (unchanged)

| Command | Purpose |
|---------|---------|
| `opsx-explore` | Explore existing specs |
| `opsx-propose` | Propose spec change |
| `opsx-apply` | Apply approved change |
| `opsx-archive` | Archive completed/rejected change |
| `opsx-sync` | Sync specs with remote |

---

## Configuration

### Issue tracker

GitHub Issues. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context. `CONTEXT.md` at root. See `docs/agents/domain.md`.

### Setup

Run `/setup-matt-pocock-skills` to reconfigure tracker or labels.
