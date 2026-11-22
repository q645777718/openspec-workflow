# Falsifiability evidence: CSD-R8-2

## Green
```
  ✅ commands: PASS
       子命令 20 个 / 命令表列出 20 行

✅ 1/1 通过
```

## Seed: remove dispatch from SUBCOMMANDS
```
seeded
  ❌ commands: FAIL
       子命令 19 个 / 命令表列出 20 行
       命令表列出了不存在的子命令：['dispatch']

❌ 0/1 通过，失败：['commands']
EXIT:1
```

## Rollback + Green
```
  ✅ commands: PASS
       子命令 20 个 / 命令表列出 20 行

✅ 1/1 通过
EXIT:0
```
