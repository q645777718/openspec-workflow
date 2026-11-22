# W0 工具链证据

## ensure --check

```text
$ bash scripts/ensure-codegraph.sh --check
PASS: codegraph 1.6.2 on PATH
```

## pin

`scripts/codegraph.pin` → `@colbymchenry/codegraph@1.6.2`（实现时 npm view 最新稳定版）

## init / status / sync

```text
$ codegraph init
Indexed 46 files · 116 nodes, 369 edges

$ codegraph status
Files: 46 · Index is up to date · Backend node:sqlite

$ codegraph sync
Already up to date
```

## explore（摘录）

```text
$ codegraph explore "how does verify.py skill-count work"
Found 40 symbols across 1 file.
Blast radius — check_skill_count (scripts/verify.py:451) — 2 callers; …
```

完整输出过长；结论：本仓索引可用，explore 返回 callers/blast radius。
