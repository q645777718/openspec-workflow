# Issue Tracker

**Type:** GitHub Issues

## Operations

### Create an issue
```bash
gh issue create --title "<title>" --label "<labels>" --body "<body>"
```

### Read an issue
```bash
gh issue view <number>
```

### Update an issue
```bash
gh issue edit <number> --add-label "<labels>" --body "<body>"
```

### Close an issue
```bash
gh issue close <number>
```

### List issues
```bash
gh issue list --label "<labels>" --state <open|closed>
```

## Triage Labels

| Role | Label |
|------|-------|
| Needs triage | `needs-triage` |
| Needs info | `needs-info` |
| Ready for agent | `ready-for-agent` |
| Ready for human | `ready-for-human` |
| Won't fix | `wontfix` |
