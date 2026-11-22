# Falsifiability evidence: CSD-R8-1

## Green
```
  ✅ dispatch: PASS
       派发表行数 = 9
       command-style-dynamic-dispatch: 无「下一跳 Command」数据行 ⇒ 形状核对无对象
       合计 Command 行 = 0

✅ 1/1 通过
```

## Seed: append Command with row-id NOT-IN-TABLE
```
seeded
  ❌ dispatch: FAIL
       派发表行数 = 9
       command-style-dynamic-dispatch: Command 行 1 条已核对
       合计 Command 行 = 1
       ERROR: command-style-dynamic-dispatch: row-id=NOT-IN-TABLE ∉ 派发表
WHY: 表外不得派
FIX: 改用配置清单中的 id，或先增补 dispatch_table 行

❌ 0/1 通过，失败：['dispatch']
EXIT:1
```

## Rollback + Green
```
  ✅ dispatch: PASS
       派发表行数 = 9
       command-style-dynamic-dispatch: 无「下一跳 Command」数据行 ⇒ 形状核对无对象
       合计 Command 行 = 0

✅ 1/1 通过
EXIT:0
```
