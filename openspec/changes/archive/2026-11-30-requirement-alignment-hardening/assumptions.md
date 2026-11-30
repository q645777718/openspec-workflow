# Assumptions: requirement-alignment-hardening

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 复用 decision store/session resume 存访谈状态 | 现有实现 | 需新存储 | 设计评审 | architect | open | 本 change |
| A2 | 仅 ZCode 可真实交互，其余宿主 NOT_EVALUATED | 环境 | 伪造风险 | Q1 | testing | open | 本 change |
| A3 | A/B 小样本只报观察值 | 指令 | 不得统计结论 | Q2 | product-manager | open | 本 change |
| A4 | 伪造确认可被 decision gate 拒绝 | 现有 trust/hash | 需新校验 | 攻击测试 | architect | open | 本 change |
| A5 | 12 场景可复用现有 CLI/脚本 | 现有脚本 | 需新 harness | 场景执行 | testing | open | 本 change |
