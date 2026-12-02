# Assumptions: unified-human-decision-orchestration

**Change**: `unified-human-decision-orchestration`
**Owner**: `product-manager`

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A-1 | 宿主模型会按信封执行原生交互 | 宿主工具存在 | H3/H2 不可用，需 H1 | 真实宿主 smoke | PM | open | 2026-12-31 |
| A-2 | 同机 Agent 与用户共享文件系统 | 同用户进程 | 无法密码学防伪 | 风险登记 + 身份验证接口 | Architect | validated | 2026-12-31 |
| A-3 | 终端可作为 H1 降级通道 | TTY 探测 | 无降级通道 | 单元测试 | Tester | validated | 2026-12-31 |
| A-4 | 未配置决策门的 change 不应被阻塞 | 兼容性要求 | 历史变更被误阻塞 | unconfigured 模式测试 | Architect | validated | 2026-12-31 |
