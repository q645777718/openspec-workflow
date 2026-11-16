# 可证伪证据：constituent-depth（MCS-R5 / 狗粮）

**构造**：将 L1（对外契约）deep 证据落点改为纯占位词 `TODO`。  
**期望**：`python3 scripts/verify.py constituent-depth` → FAIL。  
**回滚**：恢复原证据 → PASS。

## RED

```text
$ python3 scripts/verify.py constituent-depth
  ❌ constituent-depth: FAIL
       模板 constituent-depth.md: OK
       活动 change marketing-system-dogfood 构成深度表形状: 核 8 行
       ✗ marketing-system-dogfood L1 deep 证据落点为空或占位
       ✗ marketing-system-dogfood L1 deep 证据为纯占位词

❌ 0/1 通过，失败：['constituent-depth']
```

## GREEN

```text
$ python3 scripts/verify.py constituent-depth
  ✅ constituent-depth: PASS
       模板 constituent-depth.md: OK
       活动 change marketing-system-dogfood 构成深度表形状: 核 8 行

✅ 1/1 通过
```
