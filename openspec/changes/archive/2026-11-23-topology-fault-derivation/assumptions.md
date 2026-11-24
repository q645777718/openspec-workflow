# Assumptions: topology-fault-derivation

| ID | 假设 | 依据 | 若假则 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|--------|----------|-------|------|------|
| A1 | 高风险可七行皆未触发若均有理由 | 指令允许未触发+理由 | 需强制≥1 触发 | selftest 好样本 | engineering-backend-architect | open | 2026-12-20 |
| A2 | order-export 夹具整表 N/A 足够 | 既有夹具 | 更新 _seed | selftest 正样本 | engineering-backend-architect | validated | 2026-12-20 |
