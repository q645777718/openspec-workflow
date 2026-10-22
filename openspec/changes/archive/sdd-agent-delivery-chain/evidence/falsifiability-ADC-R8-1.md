# 可证伪证据 ADC-R8-1

## 基线（种红前）
```
$ python3 scripts/verify.py delivery-chain
exit=0
PASS
```

## 种红
动作：暂时移除 `templates/requirements-decomposition.md`
```
$ python3 scripts/verify.py delivery-chain
exit=1
❌ delivery-chain: FAIL
       design 条件强制: OK
       契约联调样板: OK
       契约测试一体化样板: OK
       契约发布校验样板: OK
       专家 testing-integration.md: OK
       专家 integration-diagnosis.md: OK
       专家 release-verification.md: OK
       专家清单计数=16 与文件数一致: OK
       ERROR: 缺少需求拆解模板
WHY: Phase0 出口强制产物无模板可复制
FIX: 创建 templates/requirements-decomposition.md（含需求源模式）

❌ 0/1 通过，失败：['delivery-chain']
(RED as expected; 输出含 ERROR/WHY/FIX)
```

## 回滚
```
$ python3 scripts/verify.py delivery-chain
exit=0
PASS
```

**结论**：种红后 delivery-chain FAIL 且含 FIX 提示，回滚后 PASS。绑定 AS-id = ADC-R8-1。
