# openspec-archive-change

Archives completed changes. Offers sync option before archiving, uses subagent delegation for sync.

## Usage

Invoked via: `opsx-archive`

## Behavior

1. Accept a change name (existing, fully completed change)
2. Verify all tasks in `tasks.md` are marked complete
3. Present options to user:
   a. **Archive only** — move change to archive directory
   b. **Sync then archive** — delegate sync to `openspec-sync-specs` first, then archive
   c. **Cancel** — abort

### Sync Delegation

If option (b) is chosen, delegate to:

```yaml
tool: Task
subagent_type: "engineering-technical-writer"
prompt: "Run openspec-sync-specs skill for change <name>"
```

Wait for subagent to complete before proceeding.

### Archive Operation

1. Move `openspec/changes/<change-name>/` to `openspec/changes/archive/<change-name>/`
2. Update change status in `.openspec.yaml` to `archived`
3. Update `.superpowers/progress.md` with archive timestamp
4. Produce archive report

## Archive Structure

```
openspec/changes/archive/
└── <change-name>/
    ├── .openspec.yaml    (status: archived)
    ├── proposal.md
    ├── design.md
    ├── tasks.md
    └── specs/
```

## Rollback Note

Archived changes are **read-only**. To reinstate a change, create a new proposal referencing the archive.
