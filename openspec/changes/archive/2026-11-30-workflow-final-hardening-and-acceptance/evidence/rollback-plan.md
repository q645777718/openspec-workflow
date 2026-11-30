# 回滚计划

1. 代码回滚：`git revert` 本 change 提交；新增模块 `wf/capabilities.py`、`wf/pricing.py` 可随提交回退。
2. 数据回滚：run 元数据/账本为忽略目录，不影响业务仓；无需数据回填。
3. 门禁回滚：恢复 `_requirement_hardening/_codebase_aware` 旧解析会重新开放配置关闭路径——**不推荐**，如必须回滚须登记风险。
4. 验证：回滚后跑 `python3 -m unittest discover -s tests -p 'test_*.py'` 并核对基线。
