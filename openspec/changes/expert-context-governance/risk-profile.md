# Risk Profile: expert-context-governance

**Change**: `expert-context-governance`
**声明档位**: `high`
**判定依据**: 权限/安全硬信号（跨专家上下文隔离、评审独立、Session 恢复）

## 1. 变更概览

| 项 | 值 |
|---|---|
| 受影响能力数 | 1 |
| 受影响模块数 | 4 |
| 是否改变对外接口 | 是（worker protocol 可选 context 字段，向后兼容） |
| 是否改变数据结构 / 迁移 | 否（task-graph 可选字段） |
| 是否触及权限 / 安全 | 是 |
| 是否涉及并发 / 分布式 / 顺序 | 否（串行恢复） |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|---|---|---|---|---|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 是 | `templates/context-governance.json` 角色允许/禁止来源；越权读测试 | 评审/实现隔离 |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 是 | 私有 session 不跨专家；污染标记检测；FRESH 拒绝 session | 泄漏风险 |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 否 | 无 schema 迁移 | — |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 否 | 不删除/不发布 | — |
| pii | 隐私数据 / 个人敏感信息 | 否 | 仅代码上下文；无个人信息 | — |
| payment | 支付 / 计费 / 对账 | 否 | 无 | — |
| public-api-compat | 对外接口 / 契约兼容性 | 是 | worker protocol 新增可选 context 字段；旧请求仍合法 | 兼容性 |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 否 | 串行派发；Session 单任务 | — |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 是 | Cline worker / Docker 测试 | 运行时 |
| cross-module | 跨模块 / 跨能力联动 | 是 | context / session / worker / controller | 影响面 |
| user-facing | 用户可见行为 / 交互变化 | 否 | 无 UI | — |
| observability | 日志 / 指标 / 告警 / 可运维性 | 是 | provenance/audit | 可追溯 |
| test-infra | 测试基础设施 / 基准 / 变异 | 是 | 新增单元/集成/真实 E2E | 测试面 |
| docs-only | 纯文档 / 注释 / 文案 | 否 | 有代码 | — |
| typo-only | 纯拼写 / 格式修正 | 否 | 有行为变更 | — |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | 跨模块 | — |

## 3. 档位判定

- 计算档位: high
- 声明档位: `high`
- 一致: `true`
- 升级理由: `—`

## 5. 不可走轻量路线的理由（声明 light 时必填）

- 不适用：声明 high。
