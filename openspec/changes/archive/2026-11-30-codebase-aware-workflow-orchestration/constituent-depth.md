# 构成深度表: codebase-aware-workflow-orchestration

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | profile/lifecycle/reuse JSON 与 flow_gate 入口行为 | | targetctl profile + flow_gate phase 测试 | V1-R1-1, V1-R7-1 |
| L2 | 领域/业务逻辑 | deep | discovery/profiler/assets/reuse 的判定规则 | | 21 个新增单测 | V1-R3-1, V1-R5-1, V1-R6-1 |
| L3 | 持久化 | deep | `.openspec/*.json`、`.codegraph/lifecycle.json`、lifecycle state | | 指纹/幂等/新鲜度测试 | V1-R10-1, V1-R12-1 |
| L4 | 身份/立场 | deep | 角色权限白名单 + FRESH 隔离 + consent 授权人 | | 上下文测试 + consent 测试 | V1-R8-1, V1-R13-1 |
| L5 | 可观测/运维 | deep | 每 action 记录命令/退出码/输出哈希；DEGRADED 原因 | | lifecycle actions + audit | V1-R11-1 |
| L6 | 评价/样本 | deep | MVC/DDD/混合/误导目录/复用正反样本；真实 E2E | | acceptance-samples + e2e-java | V1-R14-1, V1-R15-1 |
| L7 | 架构加深（可选链接） | N/A | 正交；见 design Seams | | | |
