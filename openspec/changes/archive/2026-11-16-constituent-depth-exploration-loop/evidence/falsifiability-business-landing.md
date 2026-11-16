# 可证伪证据：business-landing（BLD-R1）

**构造**：将拆解「## 7. 业务落地映射」标题改掉使节不可识别。  
**期望**：FAIL（缺业务落地映射节）。**回滚**后 PASS。

## RED

```text
$ python3 scripts/verify.py business-landing
  ❌ business-landing: FAIL
       ✗ constituent-depth-exploration-loop 拆解缺「业务落地映射」节
```

## GREEN

```text
$ python3 scripts/verify.py business-landing
  ✅ business-landing: PASS
       活动 change … 业务落地映射: 核 5 行
```
