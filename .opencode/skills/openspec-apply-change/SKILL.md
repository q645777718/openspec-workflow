# openspec-apply-change

Applies approved changes to the codebase following the "actions on a change" model.

## Usage

Invoked via: `opsx-apply`

## Behavior

1. Accept a change name (existing change directory under `openspec/changes/`)
2. Validate that the change has a `proposal.md` and `design.md` in approved state
3. Optionally generate per-capability spec docs under `specs/<capability>/spec.md`:

### `specs/<capability>/spec.md`

```yaml
---
capability: <name>
change: <change-name>
status: spec'd
---
```

Detailed specification:
- Requirements
- Acceptance Criteria
- Implementation Notes
- Test Strategy

4. Execute changes following the spec, one capability at a time
5. Apply changes with the following guardrails:
   - WAL-style atomic operations (backup before destructive changes)
   - Verify imports and type correctness
   - Maintain existing code style and patterns
6. After each capability, mark as complete in `tasks.md`
7. On completion, prompt user to review and run verification commands

## Verification

After applying, suggest:
- `npm run lint` / `mvn compile` (depending on stack)
- `npm run typecheck`
- Relevant unit/integration tests
