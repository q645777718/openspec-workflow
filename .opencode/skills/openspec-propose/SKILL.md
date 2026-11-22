# openspec-propose

Creates structured change proposals with design documents following OpenSpec conventions.

## Usage

Invoked via: `opsx-propose`

## Behavior

1. Accept a change request (natural language or structured input)
2. If not already explored, suggest running `opsx-explore` first
3. Create the change directory: `openspec/changes/<change-name>/`
4. Generate the following artifacts:

### `.openspec.yaml` (Change Manifest)

```yaml
schema: spec-driven
name: <change-name>
created: <ISO 8601>
status: proposed
capabilities:
  - name: <capability-1>
    description: <short desc>
```

### `proposal.md`

Sections:
- Problem Statement
- Proposed Solution
- Capabilities (list of features/fixes)
- Impact Analysis (services, files, risks)
- Alternative Approaches Considered

### `design.md`

Sections:
- Architecture Overview
- Component Diagram (textual)
- API / Contract Changes
- Data Model Changes
- Migration Strategy (if applicable)

### `tasks.md`

Checklist-structured task breakdown grouped by capability.

5. Prompt user to review, and if approved, advance status to `designed`
