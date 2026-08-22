# Engineering Skills Reference

These skills are **vendored** in `.opencode/skills/` (zh-CN edition, upstream snapshot
`9fb0161` — see `.opencode/skills/UPSTREAM.md`) and are required by the enhanced pipeline:

| Skill | Type | Phase | Purpose |
|-------|------|-------|---------|
| `grill-with-docs` | User-invoked | 0 | Alignment + docs (CONTEXT.md + ADR) |
| `domain-modeling` | Model-invoked | 0 | Sharpen domain language inline |
| `research` | Model-invoked | 1 | Investigate requirements vs codebase |
| `codebase-design` | Model-invoked | 1 | Deep module vocabulary + design |
| `to-spec` | User-invoked | 1 | Synthesize conversation into spec |
| `to-tickets` | User-invoked | 1→3 | Execution contract: tracer-bullet tickets |
| `tdd` | Model-invoked | 3 | Test-driven development discipline |
| `implement` | User-invoked | 3 | Implement from spec/tickets |
| `code-review` | User-invoked | 4 | Dual-axis (Standards + Spec) review |
| `diagnosing-bugs` | Model-invoked | on demand | 6-phase structured debugging |
| `improve-codebase-architecture` | User-invoked | Independent | Architecture health scanning |
| `resolving-merge-conflicts` | Model-invoked | 3 (on demand) | Merge/rebase conflict discipline |
| `setup-pre-commit` | Model-invoked | init (once) | Husky + lint-staged + typecheck hooks |
| `handoff` | User-invoked | cross-session | Handoff document compression |
| `wayfinder` | User-invoked | large changes | Decision tickets shared map |
| `prototype` | Model-invoked | on demand | Throwaway code to answer design questions |
| `writing-for-agents` | Model-invoked | 0/1/5 | Context-pointer writing discipline |
| `grilling` | Model-invoked | 0 (dependency) | The interview primitive |
| `setup-matt-pocock-skills` | User-invoked | init (once) | Tracker / labels / docs config |

## Installation

Nothing to install — skills are vendored. Do **not** run
`npx skills add` alongside (double-install duplicates every skill).

Then run `/setup-matt-pocock-skills` once to configure the issue tracker and labels.
