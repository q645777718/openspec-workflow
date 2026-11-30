# 质量度量（advisory）

| 指标 | 值 | 说明 |
|------|----|------|
| 全量测试 | 460 | `unittest discover` |
| 通过 | 454 | — |
| 失败 | 1 | 环境 sandbox（基线同失败，NOT_EVALUATED） |
| 跳过 | 5 | 需外部 SDK/宿主 |
| 新增定向测试 | 34 | `tests/test_final_hardening.py` |
| 新增源码模块 | 2 | `wf/capabilities.py`, `wf/pricing.py` |
| 修改模块 | 7 | audit / workflow_run / workflow_ctl / flow_gate / code_assets / context_governance / new_change |
