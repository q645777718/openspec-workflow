# 构成深度表: marketing-system-dogfood

> 狗粮 change：有新产物语义，**不适用**整表 N/A。权威为本文件；design 仅链接。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：—  
- **触发条件**：—  

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | 假装活动/渠道/摘要的可观察行为契约写在规约 | | change 内 marketing-campaign-sketch 规约 Requirements | MCS-R1-1, MCS-R2-1, MCS-R3-1 |
| L2 | 领域/业务逻辑 | deep | 创建/停用与 IX 策略是狗粮核心行为 | | 同规约 R1–R4 + IX 样本 | MCS-R1-1, MCS-R4-1 |
| L3 | 持久化 | N/A | 狗粮无业务持久化 | | | |
| L4 | 身份/立场 | N/A | 无 LLM 产品角色交付 | | | |
| L5 | 可观测/运维 | N/A | 无运行时服务 | | | |
| L6 | 评价/样本 | deep | 双向样本 + 构成深度种红 | | acceptance-samples + evidence/falsifiability-constituent-depth.md | MCS-R5-1 |
| L7 | 架构加深（可选链接） | N/A | 正交：本狗粮无 DEEPENING | | | |
| L8 | 触达真发 | shallow | 明确不真发 | upgrade: 若未来把本狗粮晋升为真发送能力时改为 deep | | |
