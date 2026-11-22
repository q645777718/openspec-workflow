# Quality Metrics: <change-name>

**Change**: `<change-name>`
**Owner**: `<engineering-code-reviewer 或指定人>`

> 语言无关：命令由**项目**提供。固定五行必须出现（名可用等价词）。
> **禁止代理指标**：复杂度 ≠ `wc -l`；重复率 ≠ `rg`/`grep`；依赖/安全 ≠ `python3 -V`；API 文档 ≠ 仅检索命令名是否出现在文档。
> 无对应工具时写 `N/A: <理由>`（单行或整表），**不要**用体量/检索/版本冒充。
> lint 证据文件须含 `exit=0` / `py_compile` / lint 工具输出，**禁止**把 `wc -l` 行数输出当作 lint 证据。

| 度量 | 命令 | 频率 | 结果 | 证据路径 | 豁免理由 |
|------|------|------|------|----------|----------|
| lint | `<项目 lint 命令>` | `<每次 PR / …>` | `<摘要>` | `<路径>` | — |
| 复杂度 | `<radon/lizard/pmd 等，或 N/A: 理由>` | `<…>` | `<摘要>` | `<路径>` | — |
| 重复率 | `<jscpd/pylint duplicate/pmd cpd，或 N/A: 理由>` | `<…>` | `<摘要>` | `<路径>` | — |
| 公共 API 文档 | `<pydocstyle/interrogate/javadoc/typedoc，或 N/A: 理由>` | `<…>` | `<摘要>` | `<路径>` | — |
| 依赖/安全 | `<pip-audit/npm audit/osv/trivy，或 N/A: 理由>` | `<…>` | `<摘要>` | `<路径>` | — |
