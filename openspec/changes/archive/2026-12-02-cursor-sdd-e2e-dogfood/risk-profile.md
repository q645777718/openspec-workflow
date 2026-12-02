# Risk Profile: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`
**声明档位**: `light`
**判定依据**: 在 Cursor 宿主上对既有 SDD 流水线做 e2e 狗粮验证；不新增业务能力、不改鉴权/数据/对外契约。

## 1. 变更概览

| 项 | 值 |
|---|---|
| 受影响能力数 | 0（验证既有流水线；不新增共享 capability） |
| 受影响模块数 | 1（本 change 证据与最小验证切片） |
| 是否改变对外接口 | 否 |
| 是否改变数据结构 / 迁移 | 否 |
| 是否触及权限 / 安全 | 否（复用既有 approval/decision，不改策略实现） |
| 是否涉及并发 / 分布式 / 顺序 | 否 |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|---|---|---|---|---|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 否 | 不改 identity verifier / reviewer 策略；仅复用已 READY 的 Cursor fallback profile（reviewer=amireux） | — |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 否 | 不引入密钥、不改加密/注入面；决策证据走既有 `decision_ctl` | — |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 否 | 无 DB / 无 schema 变更 | — |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 否 | 不做生产发布/资金/不可逆删除；归档可复盘 | — |
| pii | 隐私数据 / 个人敏感信息 | 否 | 证据不含个人敏感信息；reviewer 自述名已存在于 profile | — |
| payment | 支付 / 计费 / 对账 | 否 | 无关支付 | — |
| public-api-compat | 对外接口 / 契约兼容性 | 否 | 不改对外 API / 契约 | — |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 否 | 串行 WIP=1 狗粮；无分布式语义变更 | — |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 否 | 不改部署拓扑；只在本机 Cursor + 仓内脚本跑 | — |
| cross-module | 跨模块 / 跨能力联动 | 否 | 不改多能力业务 WHEN→THEN；验证对象是流水线宿主路径本身 | — |
| user-facing | 用户可见行为 / 交互变化 | 否 | 无终端用户产品 UI 变更；交互仅 Agent↔人类审批 chat | — |
| observability | 日志 / 指标 / 告警 / 可运维性 | 否 | 不改告警/指标系统；证据落 change 目录 | — |
| test-infra | 测试基础设施 / 基准 / 变异 | 否 | 只复跑既有 `flow_gate` / `verify.py` / `decision_ctl` / unittest，不改测试基建 | — |
| docs-only | 纯文档 / 注释 / 文案 | 否 | 含可执行门禁与证据，非纯文档 | — |
| typo-only | 纯拼写 / 格式修正 | 否 | 非 typo | — |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | 非孤立 util | — |

## 3. 档位判定

- 计算档位: `light`
- 声明档位: `light`
- 一致: `true`
- 升级理由: `—`

## 5. 不可走轻量路线的理由（声明 light 时必填）

- 无硬信号；软信号均未命中；范围限定为 Cursor 宿主上的流水线 e2e 狗粮与证据，不扩展业务功能。若验收中发现需改决策/门禁实现 ⇒ 升 `standard` 并新开修复 change。
