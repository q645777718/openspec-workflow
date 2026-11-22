# 可证伪证据：constituent-depth（IDA-R4-1）

**构造**：将 L9（空心形状核对）的证据落点改为纯占位词 `TODO`，其余不变。  
**期望**：`python3 scripts/verify.py constituent-depth` → FAIL（证据为空或占位 / 纯占位词）。  
**回滚**：恢复原证据落点 → PASS。

## RED（种入缺陷）

```text
$ python3 scripts/verify.py constituent-depth
  ❌ constituent-depth: FAIL
       模板 constituent-depth.md: OK
       活动 change implementation-depth-adjudication 构成深度表形状: 核 9 行
       ✗ implementation-depth-adjudication L9 deep 证据落点为空或占位
       ✗ implementation-depth-adjudication L9 deep 证据为纯占位词

❌ 0/1 通过，失败：['constituent-depth']
```

## GREEN（回滚后）

```text
$ python3 scripts/verify.py constituent-depth
  ✅ constituent-depth: PASS
       模板 constituent-depth.md: OK
       活动 change implementation-depth-adjudication 构成深度表形状: 核 9 行

✅ 1/1 通过
```
