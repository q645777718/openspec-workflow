# Falsifiability evidence: CSD-R10-1

## Green (before)
```
Command 式动态派发 HAS_AVOID True
派发表 HAS_AVOID True
下一跳 Command HAS_AVOID True
```

## Seed
Removed `_Avoid_` line under glossary entry 派发表 only.

## Red (after seed)
```
**派发表**:
声明式「事件/状态 → 候选专家 + 触发判据 + 优先级」表。触发语义权威在规则文档；机器可读行在配置清单；匹配与写台账步骤在执行文档。表外不得派。

HAS_AVOID False
CHECK_EXIT 1 (1=FAIL/red as required)
```

## Rollback + Green
```
Command 式动态派发 HAS_AVOID True
派发表 HAS_AVOID True
下一跳 Command HAS_AVOID True
ALL_GREEN
```
