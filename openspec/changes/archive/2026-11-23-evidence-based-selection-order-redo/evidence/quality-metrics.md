# Quality Metrics

| 度量 | 命令 | 频率 | 结果 | 证据路径 | 豁免理由 |
|------|------|------|------|----------|----------|
| lint | `python3 -m py_compile scripts/verify.py` | 每次 | exit=0 | evidence/selection/py_compile.txt | — |
| 复杂度 | N/A: 规则集量具增量，无业务模块圈复杂度门禁 | 每次 | N/A | — | 无应用代码圈复杂度工具链 |
| 重复率 | N/A: 同上 | 每次 | N/A | — | 无 jscpd 门禁 |
| 公共 API 文档 | `rg -n "selection-order" WORKFLOW.md AGENTS.md` | 每次 | hit | evidence/selection/commands-out.txt | — |
| 依赖/安全 | N/A: 未新增第三方依赖（仅标准库） | 每次 | N/A | — | stdlib only |
