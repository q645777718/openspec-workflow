# openspec-sync-specs

Agent-driven synchronization between delta specs (in change directories) and main specification files.

## Usage

Invoked via: `opsx-sync`

Invoked by: `openspec-archive-change` (via subagent delegation)

## Behavior

1. Accept a change name (or auto-detect from caller)
2. Read all spec files from `openspec/changes/<change-name>/specs/`
3. Merge delta specs into the main specification directory at `openspec/specs/`
4. Apply the following merge strategy:
   - New capabilities → append to main specs
   - Updated capabilities → diff and merge
   - Deprecated capabilities → annotate with deprecation notice (do not delete)
5. Update the main index file `openspec/specs/INDEX.md` (if exists)
6. Produce a sync report showing:
   - Files added
   - Files updated
   - Files annotated

## Conflict Resolution

If conflicts are detected between delta and main specs:
1. Flag the conflict with details
2. Present options to user:
   - Overwrite with delta
   - Keep main version
   - Manual merge

## Output

Updated files under `openspec/specs/` and a sync report.
