# Assumptions: test-effectiveness-and-readability

| ID | 假设 | 依据 | 若假则 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|--------|----------|-------|------|------|
| A1 | stdlib 足够解析 markdown 表 | 既有 verify.py | 功能残缺 | py_compile + selftest | engineering-backend-architect | validated | 2026-12-15 |
| A2 | 项目能提供 lint/复杂度等命令或合法 N/A | 语言无关设计 | 度量行空 | quality-metrics 检查 | engineering-backend-architect | open | 2026-12-15 |
| A3 | 未授权不同步运行时副本可降级 | A/B 先例 | 死文档 | DoD 降级声明 | product-manager | validated | 2026-12-15 |
