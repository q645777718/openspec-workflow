# Quality Metrics: test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`
**Owner**: engineering-code-reviewer

> 本仓为规则集/校验器量具；未安装 radon/jscpd/pydocstyle/pip-audit 等专用工具时，对应行合法 N/A，禁止 wc/rg/python3 -V 代理。

| 度量 | 命令 | 频率 | 结果 | 证据路径 | 豁免理由 |
|------|------|------|------|----------|----------|
| lint | `python3 -m py_compile scripts/verify.py` | 每次 T01/T02 / 收口 | exit=0；见证据 | evidence/quality/py-compile.txt | — |
| 复杂度 | N/A: 仓库未安装 radon/lizard/pmd 等圈复杂度工具；禁止用 wc -l 代理 | — | N/A: 无复杂度工具 | — | 无 radon/lizard/pmd |
| 重复率 | N/A: 未安装 jscpd / pylint duplicate-code / pmd cpd；禁止用 rg 定义检索代理 | — | N/A: 无重复率工具 | — | 无 jscpd/cpd |
| 公共 API 文档 | N/A: 未安装 pydocstyle/interrogate/javadoc/typedoc；禁止仅 rg 命令名出现 | — | N/A: 无文档覆盖工具 | — | 无文档工具 |
| 依赖/安全 | N/A: 未安装 pip-audit/npm audit/osv-scanner/trivy；规则集无第三方依赖清单；禁止 python3 -V 代理 | — | N/A: 无审计工具 | — | 无审计工具 |
