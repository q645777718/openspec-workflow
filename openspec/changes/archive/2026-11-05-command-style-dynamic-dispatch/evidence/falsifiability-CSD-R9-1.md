# Falsifiability evidence: CSD-R9-1

## Green (before)
```
5:## SC-1 联调失败 → 诊断 → 回流实现
14:## SC-2 已实现行为缺陷 → 现实检验 → Phase 3 修复
23:## SC-3 支援命中 vs 未命中（发布校验）
SC_COUNT=3
```

## Seed
Renamed SC-2 and SC-3 headers to XX-2 / XX-3 (only SC-1 remains).

## Red (after seed)
```
5:## SC-1 联调失败 → 诊断 → 回流实现
SC_COUNT=1
CHECK FAIL
```

## Rollback + Green
```
5:## SC-1 联调失败 → 诊断 → 回流实现
14:## SC-2 已实现行为缺陷 → 现实检验 → Phase 3 修复
23:## SC-3 支援命中 vs 未命中（发布校验）
SC_COUNT=3
```
