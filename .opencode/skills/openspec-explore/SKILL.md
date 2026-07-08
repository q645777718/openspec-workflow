# openspec-explore

Agentic codebase exploration skill for the OpenSpec workflow.
Maps architecture, data flows, and existing patterns before proposing changes.

## Usage

Invoked via: `opsx-explore`

## Behavior

1. Accept a natural-language exploration goal from the user
2. Traverse the codebase using search tools (grep, glob, read)
3. Produce a structured exploration report covering:
   - Project structure overview (directories, modules, entry points)
   - Architecture patterns (layers, IoC, middleware, routing)
   - Key data flows (request lifecycle, state management)
   - Relevant existing implementations (similar features, utilities)
   - Identified extension points and constraints
4. Output the report as a markdown document under `openspec/explorations/`

## Output

A markdown file at `openspec/explorations/<topic>-<timestamp>.md` containing:

```yaml
---
topic: <exploration topic>
timestamp: <ISO 8601>
command: opsx-explore
---
```

Followed by sections:
- Overview
- Architecture Map
- Data Flows
- Existing Patterns
- Extension Points & Constraints
- Recommendations
