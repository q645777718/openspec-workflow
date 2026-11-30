# Assumptions: expert-context-governance

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 评审角色默认 FRESH_CONTEXT | 需求 4 | 评审继承历史 | 策略/隔离测试 | engineering-software-architect | validated | 本 change |
| A2 | Session 只需本机运行目录保存 | 需求 5 未要求跨机 | 恢复范围受限 | docs 已知边界 | engineering-software-architect | validated | 本 change |
| A3 | 字节/字符近似预算足够防止滥用 | 现有 token 估算 | 预算失真 | 预算测试 | engineering-backend-architect | validated | 本 change |
| A4 | task-graph 新字段可选，旧 change 不受影响 | 兼容性 | 旧 change 失败 | schema/回归测试 | engineering-backend-architect | validated | 本 change |
