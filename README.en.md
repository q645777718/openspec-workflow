# OpenSpec Workflow

[简体中文](README.md) | **English**

**An AI-native, spec-driven development workflow for existing codebases | Codebase awareness · Requirements alignment · Reuse first · Multi-expert collaboration · Human decisions · Programmatic gates**

OpenSpec Workflow combines Spec-Driven Development (SDD), OpenSpec specifications, Matt Pocock engineering skills, and agency-agents-zh expert roles. A unified control plane coordinates requirements, design, implementation, verification, and archiving. Users interact with one lead agent; specialists collaborate within their responsibilities, users retain control of major business and technical decisions, and executable checks and real evidence govern engineering quality.

> **Documentation status (2026-11-30):** This README describes the latest target architecture and preserves verifiable existing entry points. Its source reference is the previously uploaded master snapshot `36f16ea8e9ac0105393a58796d96f6cf0b60b166`, not a newly verified remote commit. Unified real-time host approvals, default CodeGraph lifecycle management, project awareness, reuse gates, and enhanced requirements interviews are capabilities to implement or revalidate, not claims of completed delivery. This README does not supersede the frozen contract, AGENTS.md, or WORKFLOW.md.

## Contents

- [Design principles](#design-principles)
- [Overall architecture](#overall-architecture)
- [Six-phase development workflow](#six-phase-development-workflow)
- [Codebase awareness and reuse](#codebase-awareness-and-reuse)
- [Deep SDD requirements alignment](#deep-sdd-requirements-alignment)
- [Cross-host human collaboration](#cross-host-human-collaboration)
- [Multi-expert collaboration and context governance](#multi-expert-collaboration-and-context-governance)
- [Execution plane and engineering governance](#execution-plane-and-engineering-governance)
- [Quality gates and evidence](#quality-gates-and-evidence)
- [Quick start](#quick-start)
- [Repository layout and authoritative documents](#repository-layout-and-authoritative-documents)
- [Acceptance and capability status](#acceptance-and-capability-status)

## Design principles

| Principle | Engineering meaning |
|---|---|
| Codebase-Aware | Understand existing business capabilities, code, and modules before analyzing requirements and solutions. |
| Requirement-Aware | Establish genuine shared understanding with the user before formal design. |
| Architecture-Aware | Respect actual project and module architectures, conventions, and constraints. |
| Reuse-First | Discover and verify existing capabilities before choosing reuse, extension, refactoring, or new implementation. |
| Human-in-the-Loop | Users control major business, architecture, budget, and release decisions. |
| Multi-Agent | Specialist responsibilities, structured handoffs, conditional parallelism, and independent reviews. |
| Gate-Driven | Progress is governed by executable checks and evidence, not prompts alone. |
| Evidence-Driven | Decisions, requirements, code, tests, approvals, and versions are traceable. |

## Overall architecture

![OpenSpec Workflow overall architecture](docs/architecture/architecture.png)

[SVG vector diagram](docs/architecture/architecture.svg) · [Editable Draw.io source](docs/architecture/architecture.drawio)

The diagram represents the target logical architecture; component names describe responsibilities, not mandatory new files. The control plane manages state, authorization, tasks, and gates. The execution plane performs controlled model and tool calls and produces candidates. Project knowledge and human decisions are shared capabilities across all six phases. Gates operate at critical entry points rather than only at the end.

| Architecture domain | Responsibilities | Implementation principle |
|---|---|---|
| Host SPI | Host identification, capability discovery, user interaction | Encapsulate host-specific behavior in adapters. |
| Controller | Routing, phase state, DAG, recovery | The workpad is the authoritative state source; derived evidence is not a substitute. |
| Human Decision | Question classification, persistent requests, genuine authorization, recovery | Dependent tasks remain blocked until the user responds. |
| Project Knowledge | Indexes, architecture, conventions, assets, reuse | Source-backed, incrementally updated, loaded on demand. |
| Expert & Context | Roles, rule bundles, structured handoffs | Share authorized knowledge and isolate private sessions. |
| Runtime | SDK, models, tools, candidate code, isolation | Successful candidate generation does not imply gate approval. |
| Quality | G0–G5, tests, reviews, evidence validation | Follow the original contract and fail closed. |
| Governance | Budgets, auditing, permissions, recovery | End-to-end consistency and reproducibility. |

## Six-phase development workflow

Phase names follow the existing WORKFLOW.md: Phase 0 alignment, Phase 1 design and specifications, Phase 2 solution quality review, Phase 3 implementation, Phase 4 review, and Phase 5 archiving and synchronization. The following summarizes target responsibilities without redefining existing gate numbers, approval authority, or exit conditions.

![Six-phase development workflow](docs/architecture/workflow-phases.png)

[SVG vector diagram](docs/architecture/workflow-phases.svg)

| Phase | Main activities | Typical artifacts and controls |
|---|---|---|
| Initialization (not an additional phase) | Host probing, project discovery, index health checks | Project profile, index manifest, engineering conventions, asset map |
| Phase 0 | Intent analysis, existing capability discovery, dynamic interviews, independent adversarial requirements review | Requirements breakdown, assumption ledger, shared understanding, genuine confirmation, G0 |
| Phase 1 | Constraint analysis, local research first, external research and experiments when necessary, architecture selection and reuse analysis | proposal/design/specs, ADRs, reuse evidence, testable quality attributes |
| Phase 2 | Independent solution quality review, acceptance equivalence classes and adversarial cases, task planning and conflict checks | QC, acceptance cases, task contracts, DAG, test strategy |
| Phase 3 | Pre-implementation retrieval, isolated execution, candidate application, tests and end-to-end business evidence | Candidate code, logs, tests, handoffs, integration and merge evidence |
| Phase 4 | Independent code and specification review, architecture consistency, regression and defect feedback | review-report, requirements traceability, review and release verification evidence |
| Phase 5 | Authorized archiving, shared specification synchronization, necessary release confirmation, knowledge refresh | Archived Change, final evidence, updated project profile and indexes |

Major decisions may arise in any phase. The unified decision center pauses dependent tasks. Defects return to the responsible phase; material requirements changes return to the relevant portion of Phase 0, rather than automatically restarting the entire workflow.

## Codebase awareness and reuse

![Codebase awareness and reuse](docs/architecture/codegraph-reuse.png)

[SVG vector diagram](docs/architecture/codegraph-reuse.svg)

### Automatic initialization and index lifecycle

Normal SDD startup should automatically prepare a valid index without requiring `--codegraph` or a prior manual `codegraph init`. Reuse valid indexes and account for workspace identity, branches, uncommitted changes, additions, deletions, renames, dependency configuration, and tool version changes. Candidate contents from separate projects or Worktrees must remain isolated; refresh relevant knowledge after merging.

When CodeGraph is unavailable, use AST, LSP, symbol/full-text search, and dependency analysis as supported fallbacks, recording their scope. Block when critical evidence is insufficient. Where the original contract explicitly requires real CodeGraph execution, fallback cannot be presented as a pass. Automatic installation or external source-code transmission requires existing authorization.

### Architecture and engineering profiles

| Profile | Contents |
|---|---|
| Project profile | Languages, build tools, modules, dependencies, entry points, technology stack |
| Architecture profile | MVC, DDD, hexagonal, event-driven characteristics and actual dependency direction; mixed or unknown architectures are allowed |
| Engineering conventions | Naming, layering, DTOs, exceptions, logging, transactions, caching, tests, permissions, deployment practices |
| Business capability map | Entities, states, entry points, upstream/downstream interactions, relevant tests |
| Code asset map | Shared components, interfaces, methods, callers, applicability, limitations |

Identify architecture using source code, dependencies, and responsibilities rather than directory names alone. Distinguish confirmed facts, inference, formal rules, and exceptions; historical violations do not automatically become conventions. Prioritize deep support for Java/Spring/Maven/Gradle and disclose the actual support matrix for other languages.

### Reuse decisions and verification

For example, when adding idempotency to device alarms, first discover existing idempotency executors, locks, and alarm deduplication services. Read interfaces, implementations, callers, and tests to assess business semantics, thread safety, performance, and module boundaries. Reuse when suitable, extend when partially suitable, refactor when justified, and create new implementations only when existing ones are unsuitable. A single unsuccessful search is insufficient justification for a new core capability.

Record real queries, source references, candidate assessments, decisions, and impact. Major shared-component replacements, new frameworks, and broad refactoring require human decisions. Verify actual call relationships after implementation, rather than relying on a reuse claim in a report.

## Deep SDD requirements alignment

Reuse existing `grill-with-docs`, `domain-modeling`, `cross-capability-probe`, and G0 capabilities instead of building a duplicate requirements system.

![Requirements interview state machine](docs/architecture/requirement-interview.png)

[SVG vector diagram](docs/architecture/requirement-interview.svg)

Interviews are not fixed questionnaires. Examine existing business capabilities, code, configuration, and tests first. Identify the real objective, scope, roles, states, exceptional cases, cross-capability interactions, authorization, consistency, non-functional requirements, and acceptance conditions. Investigate facts independently, delegate low-risk technical details to experts, and ask users to confirm critical business rules and trade-offs. Preserve the minimum number of adversarial requirements cases required by the original contract without treating quantity as a substitute for quality.

**Example (expected behavior, not a measured run):** A user requests intelligent diagnosis for device alarms. The expert first discovers existing alarm consolidation and diagnosis services, then asks which alarms should trigger diagnosis, whether diagnoses for the same device should be consolidated, whether insufficient evidence should lead to abstention, and how human handling should follow. User answers dynamically update requirements and acceptance criteria. An independent adversarial review checks for omissions. The final shared-understanding summary is presented for user confirmation before G0 passes.

The requirements ledger distinguishes original user input, genuine answers, explicit decisions, engineering facts, expert inference, and unverified assumptions. Unresolved blockers, fabricated confirmations, confirmations from other Changes, and obsolete confirmations must prevent relevant progress. A detailed requirements document does not automatically constitute shared understanding. Valid existing confirmations may be reused. Material changes trigger impact analysis across requirements, designs, tasks, candidates, tests, and gates without unnecessarily rerunning unrelated steps.

## Cross-host human collaboration

![Human decision interaction sequence](docs/architecture/human-decision-sequence.png)

[SVG vector diagram](docs/architecture/human-decision-sequence.svg)

| Decision level | Examples | Behavior |
|---|---|---|
| L1 Autonomous | Local implementation, naming, low-risk tests | Expert decides independently. |
| L2 Conditional human involvement | Major solution disagreements, ambiguity, authorization limits | Ask the user when conditions are met. |
| L3 Mandatory human involvement | Contract-mandated approvals, major scope/architecture changes, risk authorization, release | Require a valid user decision. |

Target host coverage: P0 includes ZCode, Cursor, Claude Code, OpenAI Codex, and Cline; P1 includes Roo Code, Windsurf, GitHub Copilot, Gemini CLI, and OpenCode. Generic terminal and extensible adapters are also planned. This is target coverage, not a claim that all hosts have passed acceptance.

| Capability level | Actual interaction |
|---|---|
| H3 | Native structured host dialog |
| H2 | Native host question/confirmation control |
| H1 | Genuine chat or terminal interaction with disclosed fallback |
| H0 | No trusted human channel; block tasks requiring a human decision |

Probe actual host interfaces. If a native tool is callable only by the host model, the controller emits a structured event and delegates interaction to the host; do not invent a Python-to-UI API. Bind decisions to the user source, decision/run/change/task identifiers, options, requirements and gate hashes. Timeout is not consent. Deduplicate identical requests, coordinate related requests, and restore pending requests after restart. Human decisions cannot waive non-waivable quality gates.

## Multi-expert collaboration and context governance

![Multi-expert collaboration and context governance](docs/architecture/expert-collaboration.png)

[SVG vector diagram](docs/architecture/expert-collaboration.svg)

Experts define who performs the work; Skills define how it is done. Users interact with one lead agent, while specialist tasks follow existing routing and responsibility boundaries. Three collaboration modes are used: serial, read-only parallel, and isolated parallel. Dependent tasks wait for valid upstream artifacts; conflicting write sets must not run blindly in parallel. Integration and authoritative state updates use controlled serialization or equivalent deterministic coordination.

| Context layer | Contents |
|---|---|
| L0 | Global and phase-specific rule bundles |
| L1 | Project architecture and conventions |
| L2 | Modules, business capabilities, code assets |
| L3 | Change/task requirements, relevant source, decisions, tests, structured handoffs |
| L4 | Expert-private sessions and execution history |

| Strategy | Semantics |
|---|---|
| ARTIFACT_ONLY | Share authorized structured artifacts across experts by default, not complete sessions. |
| SESSION_RESUME | Resume the same expert/task only when identity, input, gates, and versions match. |
| SELECTIVE_CONTEXT | Select necessary context from authorized sources. |
| FRESH_CONTEXT | Independent reviewers do not inherit private developer sessions but may read authorized evidence. |

Mandatory isolation rules take precedence over task-declared strategies. Retrieve by role: requirements experts examine business flows, architects examine dependencies and conventions, developers examine relevant implementations and reuse candidates, test experts examine impact and tests, and reviewers examine independent evidence. Valid project knowledge caches may be shared; private sessions must remain isolated. Never inject the entire project index indiscriminately into model inputs.

## Execution plane and engineering governance

Reuse the existing Python control plane and Node Cline SDK execution plane. Additional Runtime, Model, and Tool SPIs are extension targets, not proof that all adapters exist. Host, runtime, and model are separate concepts: for example, Cursor may provide user interaction, Cline may execute tasks, and DeepSeek may provide inference, subject to actual integration support.

- **Permissions and isolation:** OS sandboxes, Worktrees, and file/tool allowlists serve different purposes. Worktrees are not security sandboxes. Tasks requiring strong isolation must not silently downgrade. Exclude secrets, unrelated build artifacts, and unauthorized directories.
- **Cost:** Model pricing or conservative upper bounds, token and monetary budgets, concurrent reservations, Usage settlement, failed-call accounting, and idempotent deduplication. Monetary overspending or missing ledgers must not pass validation.
- **Recovery:** Task leases, bounded retries, durable candidates, input and gate fingerprints. Handle interruption around model calls, candidate writes, Apply, Commit, and Merge. Avoid duplicate commits and accounting or reuse of invalid candidates. If a provider lacks idempotency and the call outcome is unknown, disclose pending cost confirmation and recovery limitations.
- **Performance:** Layered discovery for large projects, caching, incremental indexing, on-demand retrieval, bounded concurrency, and context budgets. Do not repeat confirmed questions or force exhaustive interviews for low-risk requests.
- **Audit:** Associate run metadata, log chains, evidence indexes, cost ledgers, approval events, and candidate versions. Hash validation does not establish evidence completeness or genuine user authorization. Missing mandatory evidence must prevent final acceptance.

## Quality gates and evidence

The original G0–G5 definitions, applicability, and Fatal/Advisory rules remain governed by the frozen contract, AGENTS.md, WORKFLOW.md, configuration, and validation code. Embed additional checks in applicable gates rather than creating a bypassable parallel process.

| Check | Main validation | Owner |
|---|---|---|
| Project Discovery | Genuine, version-matched project and relevant module knowledge | Project knowledge component / requirements expert |
| Index Freshness | Index identity, freshness, fallback evidence | Lifecycle manager |
| Requirement Readiness | Closed blockers, completed adversarial review, genuine requirements confirmation | Requirements expert / user / G0 |
| Reuse First | Actual queries, candidate assessment, necessity of new implementation | Architecture and development experts |
| Architecture Consistency | Module boundaries, conventions, new violations | Independent review / deterministic validation |
| Decision Integrity | Genuine user source, authority, version and hash | Decision Broker / gate |
| Evidence Integrity | Required files, index, log chain, ledger, completion state | Verifier / independent acceptance |

Each check requires five elements: **artifact + executable validation + main-flow gate location + positive and negative cases + accountable role**. Programs enforce deterministic rules; experts assess business semantics and architectural suitability using source evidence. Requirements traceability follows `requirement ID → user decision → design/specification → task → code → test → evidence → gate`.

## Quick start

The commands below are taken from the uploaded snapshot's README and entry points. They do not prove that target enhancements have been delivered. Check versions, permissions, and environment before using them in a target repository.

### 1. Environment and installation

- Git and Python 3; Cline Runtime additionally requires Node.js ≥ 22, npm, and valid model credentials.
- Install CodeGraph according to its actual version; strong-isolation tests require Docker or an equivalent mechanism recognized by the contract.
- Existing host installation scripts primarily mount Cursor/ZCode integrations; use actual available entry points for other hosts.

```bash
git clone https://gitee.com/October123123/openspec-workflow.git
cd openspec-workflow
./scripts/install-agent-runtime.sh
python3 scripts/verify.py pinned-skills
```

Pinned slash commands: `/sdd`, `/workflow-conductor`, `/cross-capability-probe`, `/business-closed-loop-check`. OpenCode can use `/setup-matt-pocock-skills` to initialize configuration and the `opsx-*` commands as described in the original documentation.

### 2. Install into a target repository

```bash
# Inspect changes before installation
python3 scripts/targetctl.py init --target /abs/repo --dry-run
python3 scripts/targetctl.py init --target /abs/repo
python3 scripts/targetctl.py check --target /abs/repo
python3 scripts/targetctl.py doctor --target /abs/repo
```

For existing installations, inspect with `targetctl.py upgrade --target /abs/repo --dry-run`; the default conflict strategy is abort. Installation should not overwrite existing local changes in the target repository. Install SDK dependencies using the lockfile (the installer does not distribute node_modules).

### 3. Start SDD

Enter `/sdd` in a host with correctly mounted rules and skills, then describe the requirement. The target experience includes automatic project discovery, proactive requirements interviews, core decision interaction, shared understanding, and six-phase execution. Default CodeGraph initialization and native host interaction in the referenced snapshot still require implementation or acceptance; this target experience is not a guarantee of current behavior.

### 4. Cline Runtime (existing entry points)

```bash
(cd runtime/cline && npm ci --ignore-scripts && npm test && npm run probe)
python3 scripts/workflow_ctl.py doctor --from-zcode deepseek
# Run Phase 3 only when genuine prerequisite gates and task contracts are satisfied
python3 scripts/workflow_ctl.py run --target /abs/repo \
  --change-dir /abs/repo/openspec/changes/CHANGE_NAME \
  --phase 3 --from-zcode deepseek --run-dir /abs/outside/run --sandbox docker
python3 scripts/workflow_ctl.py verify --run-dir /abs/outside/run
```

`--from-zcode deepseek` is an existing model-configuration loading method, not a requirement that Cline use ZCode as its host. See `--help` and the [Cline integration guide](docs/ext/cline-runtime.md) for other options. The existing `--codegraph` switch is explicit; automatic preparation and use are targets of the enhancement. Use an authorized run directory outside the workspace. Real calls incur costs. Success from `workflow_run.py` indicates candidate production, not formal acceptance.

### 5. Validation and regression

```bash
python3 scripts/verify.py selftest
python3 scripts/verify.py all
python3 -m pytest -q tests/ --tb=short
(cd runtime/cline && npm test)
```

`verify.py all`: exit 0 means applicable groups passed, 1 means failure, and 2 means at least one group is NOT EVALUATED (for example, no active Change). Consult `--help` and WORKFLOW.md for subcommands. These commands describe how to rerun checks; this README preparation did not execute them again.

## Repository layout and authoritative documents

```text
.
├── README.md                 # Chinese architecture overview and quick start
├── README.en.md              # English edition
├── AGENTS.md                 # Expert routing, responsibilities, hard constraints (authoritative)
├── WORKFLOW.md               # Phase steps, exits, gates, budgets (authoritative)
├── CONTEXT.md                # Domain terminology
├── runtime-skills/           # SDD / conductor and other host skills
├── runtime/cline/            # Node SDK Worker / protocol / dependency lockfile
├── scripts/
│   ├── targetctl.py          # Target installation and checks
│   ├── workflow_ctl.py       # Control-plane entry point
│   ├── workflow_run.py       # Single-task candidate execution
│   ├── flow_gate.py          # Phase gates
│   ├── verify.py             # Engineering validation
│   └── wf/                   # DAG / context / session / audit / recovery, etc.
├── templates/                # Specification, contract, acceptance, handoff templates
├── .opencode/                # OpenCode experts, commands, embedded skills
├── agents/                   # Cursor-layout expert copies
├── openspec/
│   ├── config.yaml           # Configuration and gate declarations
│   ├── specs/                # Shared specifications
│   └── changes/              # Active Changes and archive
└── docs/                     # ADRs, extensions, glossary, test evidence
```

Audit and reuse existing code before introducing target modules. Logical components in the diagrams are not promises of new directories. Store project knowledge separately from Change evidence and reference it by project/workspace/version rather than copying entire indexes.

Authoritative entry points: [AGENTS.md](AGENTS.md) · [WORKFLOW.md](WORKFLOW.md) · [Glossary](docs/glossary.md) · [ADRs](docs/adr/) · [Extensions](docs/ext/README.md) · [Pinned skills](runtime-skills/PINNED.md) · [Cline evidence](docs/testing/evidence/cline-runtime/) · [Archived Changes](openspec/changes/archive/). This README provides navigation and an architecture view, not new hard phase constraints. In case of conflict, follow the frozen contract and complete formal change review.

## Acceptance and capability status

| Capability | Known snapshot status / target |
|---|---|
| Six phases, original gates, task scheduling, Cline Runtime | Existing implementation and partial execution evidence; not proof of complete independent acceptance. |
| Expert context governance | Four-strategy foundation exists; mandatory isolation and main-flow negative tests require verification. |
| CodeGraph | Explicit queries and test evidence exist; default lifecycle and comprehensive project awareness are enhancement targets. |
| Requirements interviews | Existing Skills and G0; dynamic state, genuine confirmation, and bypass prevention require enhancement or revalidation. |
| Host interaction | Some mounting and approval rules exist; cross-host real interaction remains to be verified. |
| Cost and audit | Existing foundations; previously identified monetary and empty-evidence validation defects require verified fixes. |
| Independent acceptance and release | No pass claimed; judge final candidate code and actual test evidence. |

### Acceptance identifiers and traceability

Original frozen A-series requirements remain authoritative (the supplied handoff contract defines A01–A12; follow any separately defined formal A13 if present). CB and RA identifiers do not replace the original contract. Unified human decisions retain their separate acceptance matrix, with real interaction evaluated per host.

| ID | Codebase awareness and reuse | ID | Requirements alignment |
|---|---|---|---|
| CB01 | Automatic project discovery | RA01 | Normal SDD entry and interview |
| CB02 | Automatic CodeGraph lifecycle | RA02 | Project-aware requirements analysis |
| CB03 | Architecture identification accuracy | RA03 | Genuine intent recognition |
| CB04 | Engineering convention identification | RA04 | Implicit requirements and cross-capability interactions |
| CB05 | Code asset discovery | RA05 | Question classification and interview efficiency |
| CB06 | Reuse-first decisions | RA06 | Multi-turn interview state machine |
| CB07 | Six-phase main-flow integration | RA07 | Requirements provenance and assumption governance |
| CB08 | Role-specific expert context | RA08 | Independent adversarial requirements review |
| CB09 | Programmatic gates | RA09 | Genuine user interaction |
| CB10 | Index freshness and incremental updates | RA10 | Shared-understanding confirmation |
| CB11 | Recovery and fallback | RA11 | G0 requirements readiness gate |
| CB12 | Cost and performance governance | RA12 | Requirements change realignment |
| CB13 | Major human decisions | RA13 | Expert inheritance of requirements context |
| CB14 | Real business E2E | RA14 | Bypass and fabricated approval prevention |
| CB15 | Independent acceptance and original-function regression | RA15 | Complete requirements-to-code engineering loop |

Required validation includes first startup without an index, valid index reuse, MVC/DDD/mixed architecture and misleading directory structures, correct and inappropriate reuse, vague and complete requirements, cross-capability interactions, user rejection/nonresponse/modification, fabricated approvals, direct-entry bypass, Worktree isolation, partial parallel failures, budget overruns, empty audit evidence, and full existing-codebase business E2E. Label real host interaction, real model calls, real isolation, and simulated tests separately. A/B tests should measure requirements omissions, reuse, architecture violations, quality, duration, and tokens with identical tasks and models and comparable budgets. Do not fabricate outcomes.

Acceptance artifacts record Git SHA, source locations, main-flow call chains, commands, exit codes, positive and negative evidence, raw logs, evidence hashes, and defect severity. Existing evidence may be reused after version and coverage checks. Independent reviewers must not inherit private development sessions or modify the code under review. Use PASS / FAIL / NOT_EVALUATED; missing environments must not be presented as a pass. Claim overall acceptance only after all applicable mandatory requirements and release conditions are satisfied and blocking defects are closed.

## License

MIT (retained from the original README declaration).
