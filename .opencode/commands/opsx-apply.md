# opsx-apply

Apply an approved change to the codebase.

## Usage

```
opsx-apply <change-name>
```

## Description

Invokes `openspec-apply-change` skill to execute an approved change.
Generates capability specs, applies changes one by one, and verifies
correctness with linting and typechecking.
