# Quality Metrics: requirement-ambiguity-mapping

| 度量 | 命令 | 频率 | 结果 |
|------|------|------|------|
| lint | `python3 -m py_compile scripts/verify.py` | 每次收口 | exit=0；见 evidence/quality/py-compile.txt |
| 复杂度 | N/A | — | N/A: 无 radon/lizard/pmd |
| 重复率 | N/A | — | N/A: 无 jscpd/cpd |
| 公共 API 文档 | N/A | — | N/A: 无 pydocstyle/interrogate |
| 依赖/安全 | N/A | — | N/A: 无 pip-audit/osv/trivy |
