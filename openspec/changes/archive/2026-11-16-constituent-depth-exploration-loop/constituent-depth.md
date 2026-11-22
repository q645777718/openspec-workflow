# 构成深度表: constituent-depth-exploration-loop

> 本 change 引入新门禁语义，**不适用**整表 N/A。与业务落地主路径**正交**。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：—  
- **触发条件**：—  

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | N/A | 无跨端业务 API | | | |
| L2 | 领域/业务逻辑 | deep | 业务落地主路径规则是核心行为 | | `openspec/specs/business-landing-depth/spec.md` | BLD-R1-1 |
| L3 | 持久化 | N/A | 无业务库 | | | |
| L4 | 身份/立场 | N/A | 非 LLM 角色产品 | | | |
| L5 | 可观测/运维 | shallow | 仅校验器输出 | upgrade: 连续假绿需仪表盘时升 deep | | |
| L6 | 评价/样本 | deep | 双向样本+种红 | | acceptance-samples + evidence | BLD-R5-1 |
| L7 | 架构加深（可选链接） | N/A | 正交：条件触发复用 DEEPENING，本 change 无运行时加深 | | | |
| L8 | 门禁接线 | deep | G2 + 命令表 + R11 | | AGENTS/WORKFLOW/gate-quality | BLD-R2-1, BLD-R5-1 |
