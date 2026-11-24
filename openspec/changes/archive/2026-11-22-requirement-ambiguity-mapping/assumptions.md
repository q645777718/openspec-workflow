# 假设台账: requirement-ambiguity-mapping

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | advisory 默认 + strict 升严足够 | 既有 intake/trace 模式 | 误伤绿仓 | selftest soft/strict | engineering-backend-architect | validated | 2026-12-15 |
| A2 | 样例 order-export 同步后正样本可过 | _seed_cc_change 拷贝样例 | 能力补全正样本红 | selftest 正样本 | engineering-backend-architect | validated | 2026-12-15 |
| A3 | 不改上游技能不影响本能力 | Non-Goals | 技能漂移误责 | verify.py skills | 主 Agent | validated | 2026-12-15 |
