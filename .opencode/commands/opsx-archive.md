# opsx-archive

Archive a completed change.

## Usage

```
opsx-archive <change-name>
```

## Description

Invokes `openspec-archive-change` skill to archive a completed change.
Before archiving, offers to sync specs first via subagent delegation.
Archived changes are moved to `openspec/changes/archive/<change-name>/`.
