# 构成深度表: implementation-depth-adjudication

> 本 change 引入新可执行产物语义（深度表 + verify），**不适用**整表 N/A。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：—  
- **触发条件**：—  

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | N/A | 无跨端 HTTP/MQ | | | |
| L2 | 领域/业务逻辑 | deep | 深度裁决规则与取值纪律是本 change 核心行为 | | `openspec/specs/implementation-depth/spec.md` + AGENTS/WORKFLOW 接线段 | IDA-R1-1, IDA-R2-1 |
| L3 | 持久化 | N/A | 无业务持久化 | | | |
| L4 | 身份/立场 | N/A | 非产品 LLM 角色交付；人设库属 Non-Goals | | | |
| L5 | 可观测/运维 | shallow | V1 仅校验器输出，无独立仪表盘 | upgrade: 连续两 change 因深度假绿需人工翻日志时升级为门禁度量节 | | |
| L6 | 评价/样本 | deep | 双向样本 + verify selftest/夹具 | | `acceptance-samples.md` + `evidence/falsifiability-constituent-depth.md` | IDA-R5-1, IDA-R6-1 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design §3/§5，不并进本表 fatal | | | |
| L8 | 门禁接线 | deep | G2/G3/config/命令表必须接上 | | `openspec/config.yaml` gates.G2.paths + WORKFLOW 命令表 + Phase 2/3 检查项 | IDA-R3-1, IDA-R4-1 |
| L9 | 空心形状核对 | deep | G3 对 deep 证据落点做占位拒绝 | | `scripts/verify.py` constituent-depth 证据核 | IDA-R4-1 |
