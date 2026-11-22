# Domain Docs Layout

**Layout:** Single context

## Structure

```
/
├── CONTEXT.md         ← Domain glossary (terms + definitions only)
├── docs/
│   └── adr/           ← Architecture Decision Records
├── openspec/
│   ├── specs/         ← Shared specifications
│   └── changes/       ← Change proposals
└── src/               ← Implementation
```

## Consumer Rules

1. `CONTEXT.md` contains ONLY domain glossary terms — no implementation details, no specs.
2. ADRs created only when: hard to reverse + surprising without context + real trade-off.
3. Skills update `CONTEXT.md` inline as decisions crystallise — never batch.
4. `openspec/specs/` and `openspec/changes/` managed by OpenSpec workflow (`opsx-*` commands).
