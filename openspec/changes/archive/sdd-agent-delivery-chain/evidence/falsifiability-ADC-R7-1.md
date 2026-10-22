# 可证伪证据 ADC-R7-1

## 基线（种红前）
```
$ python3 scripts/verify.py delivery-chain
exit=0
✅ delivery-chain: PASS
       需求拆解模板: OK
       design 条件强制: OK
       契约联调样板: OK
       契约测试一体化样板: OK
       契约发布校验样板: OK
       专家 testing-integration.md: OK
       专家 integration-diagnosis.md: OK
       专家 release-verification.md: OK
       专家清单计数=16 与文件数一致: OK

✅ 1/1 通过
```

## 种红
动作：暂时删除 `.opencode/agents/testing-integration.md`
```
$ python3 scripts/verify.py delivery-chain
exit=1
❌ delivery-chain: FAIL
       需求拆解模板: OK
       design 条件强制: OK
       契约联调样板: OK
       契约测试一体化样板: OK
       契约发布校验样板: OK
       专家 integration-diagnosis.md: OK
       专家 release-verification.md: OK
       ERROR: 缺专家文件 testing-integration.md
WHY: 交付链角色未落地
FIX: 在 .opencode/agents/ 创建并含职责边界段
       ERROR: 清单计数 16 ≠ 专家文件数 15
WHY: 会稀释匹配或漏装角色
FIX: 同步 AGENTS.md 标题计数与 .opencode/agents/*.md

❌ 0/1 通过，失败：['delivery-chain']
(RED as expected)
```

## 回滚
```
$ python3 scripts/verify.py delivery-chain
exit=0
✅ delivery-chain: PASS
       需求拆解模板: OK
       design 条件强制: OK
       契约联调样板: OK
       契约测试一体化样板: OK
       契约发布校验样板: OK
       专家 testing-integration.md: OK
       专家 integration-diagnosis.md: OK
       专家 release-verification.md: OK
       专家清单计数=16 与文件数一致: OK

✅ 1/1 通过
```

**结论**：种红后 delivery-chain FAIL，回滚后 PASS。绑定 AS-id = ADC-R7-1。
