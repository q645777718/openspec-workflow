# Risk Profile: codebase-aware-workflow-orchestration

**Change**: `codebase-aware-workflow-orchestration`
**声明档位**: `high`
**判定依据**: 触及审批/身份（authz/security）、跨模块接线（cross-module）、宿主交互（user-facing）、
多 Agent 恢复（concurrency-distributed）、证据与审计（observability）。任一即为硬信号。

## 1. 变更概览

| 项 | 值 |
|---|---|
| 受影响能力数 | 2（workflow-orchestration、human-decision-orchestration）|
| 受影响模块数 | 7（flow_gate/verify/decision/context/workflow_ctl + runtime-skills + host adapters）|
| 是否改变对外接口 | 是（CLI 子命令、worker/decision 协议、门禁入口行为）|
| 是否改变数据结构 / 迁移 | 是（需求基线/ledger/interview state 新结构；无 DB 迁移）|
| 是否触及权限 / 安全 | 是（伪造确认、L3 审批、indentity/trust）|
| 是否涉及并发 / 分布式 / 顺序 | 是（多 Agent、恢复、DAG/lease、问题去重）|

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|---|---|---|---|---|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 是 | `wf/decision/policy.py` L3 信任/身份要求；需求确认将复用 | 伪造或代填确认可污染需求基线 |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 是 | 决策 hash 绑定、签名存储、trust 分级 | 绕过/重放/降级攻击面 |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 否 | 无数据库；新增 JSON 证据文件 | 旧数据无需迁移 |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 是 | 自动 `codegraph init` 写目标仓索引；自动探针可能改工作区 | 需 consent + 可回滚/可清理 |
| pii | 隐私数据 / 个人敏感信息 | 否 | 只处理需求/代码元数据；敏感路径已过滤 | 低 |
| payment | 支付 / 计费 / 对账 | 否 | 不涉及 | 无 |
| public-api-compat | 对外接口 / 契约兼容性 | 是 | 新增 verify 子命令、flow_gate 入口行为、worker 协议 | 存量 change 可能受门禁策略影响 |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 是 | DAG lease、session resume、访谈恢复 | 恢复错配/重复提问/顺序错乱 |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 是 | CodeGraph CLI/MCP、宿主适配器、多宿主探测 | 环境差异导致行为不一致 |
| cross-module | 跨模块 / 跨能力联动 | 是 | 需求→设计→实现→测试→审查全链 | 一处判据接线失效全链失真 |
| user-facing | 用户可见行为 / 交互变化 | 是 | 宿主原生提问/确认/暂停恢复 | 交互失败导致流程阻塞或误确认 |
| observability | 日志 / 指标 / 告警 / 可运维性 | 是 | 证据/哈希/审计/台账 | 证据不可复跑则门禁不可信 |
| test-infra | 测试基础设施 / 基准 / 变异 | 是 | 正反样本、A/B、真实 E2E | 无负样本则判据可被绕过 |
| docs-only | 纯文档 / 注释 / 文案 | 否 | 含源码与门禁行为变更 | 不能走轻量 |
| typo-only | 纯拼写 / 格式修正 | 否 | 同上 | 不能走轻量 |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | 跨模块 | 不能走轻量 |

## 3. 档位判定

- 计算档位: `<运行 flow_gate.py start 后由脚本写入 .flow/route.json>`
- 声明档位: `high`
- 一致: `true`
- 升级理由: authz/security/cross-module/user-facing 硬信号

## 5. 不可走轻量路线的理由（声明 light 时必填）

不适用（声明 high）。理由：改动门禁语义与审批路径，属规则变更类 change，须完整流水线。
