# Assumptions: verify-json-summary

**Change**: `verify-json-summary`
**Owner**: engineering-backend-architect

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | Python 3 标准库 `json` 足够 | 现有脚本无第三方依赖 | 需引依赖，违反硬约束 | `py_compile` + 实际运行 | backend | validated | 2026-12-01 |
| A2 | 退出码语义不变 | CLI 合同 | CI 误判 | 比较 `--json` 与人类输出 | backend | validated | 2026-12-01 |
| A3 | rows 含 lines 可接受 | 检查行数有限 | payload 过大 | 运行 `all --json` 看体积 | backend | open | 2026-12-15 |
