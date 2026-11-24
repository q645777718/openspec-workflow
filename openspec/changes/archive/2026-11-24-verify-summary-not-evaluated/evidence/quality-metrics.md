# Quality Metrics: verify-summary-not-evaluated

| 度量 | 命令 | 频率 | 结果 | 证据 |
|------|------|------|------|------|
| lint | `python3 -m py_compile scripts/verify.py scripts/mutation-verify-summary.py` | 每次 G3 | exit=0（无语法错误） | evidence/gates/py-compile.txt |
| 复杂度 | N/A: 仓库未安装 radon/lizard，无法给出圈复杂度实测 | — | N/A | 触发条件 = 安装复杂度工具时补实测 |
| 重复率 | N/A: 仓库未安装 jscpd/pylint，无法给出重复率实测 | — | N/A | 触发条件 = 安装重复率工具时补实测 |
| 公共 API 文档 | N/A: 无公共 API 库，校验器为内部 CLI | — | N/A | 触发条件 = 抽出公共库并对外发布时 |
| 依赖/安全 | N/A: 仓库未安装 pip-audit/osv/trivy；本 change 不新增依赖 | — | N/A | 触发条件 = 引入第三方依赖时 |
