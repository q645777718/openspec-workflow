# Risk Profile: <change-name>

**Change**: `<change-name>`
**声明档位**: `light`
**判定依据**: <一句话说明为什么是这个档位；不能只写"改动小">

> 档位只决定**并列文档的深度**，不决定是否执行门禁：三档都必须过 G0 / G2 / G3 / G4 / G5。
> 声明 `light` 前必须逐行填写风险信号表；有硬信号或证据不足 ⇒ 不得声明 light。

## 1. 变更概览

| 项 | 值 |
|----|----|
| 受影响能力数 | `<整数>` |
| 受影响模块数 | `<整数>` |
| 是否改变对外接口 | `<是/否>` |
| 是否改变数据结构 / 迁移 | `<是/否>` |
| 是否触及权限 / 安全 | `<是/否>` |
| 是否涉及并发 / 分布式 / 顺序 | `<是/否>` |

## 2. 风险信号表

> 每一个 signal-id 必须出现且只出现一次；`是否命中` ∈ {是, 否, 未知}。
> 命中或未知时 `证据` 必须给出可核对事实（文件路径 / 命令输出 / 配置键），不得写 `—` / `TODO`。

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|-----------|------|----------|------|------|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 否 | <文件/命令/配置> | <影响或 —> |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 否 | <...> | <...> |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 否 | <...> | <...> |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 否 | <...> | <...> |
| pii | 隐私数据 / 个人敏感信息 | 否 | <...> | <...> |
| payment | 支付 / 计费 / 对账 | 否 | <...> | <...> |
| public-api-compat | 对外接口 / 契约兼容性 | 否 | <...> | <...> |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 否 | <...> | <...> |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 否 | <...> | <...> |
| cross-module | 跨模块 / 跨能力联动 | 否 | <...> | <...> |
| user-facing | 用户可见行为 / 交互变化 | 否 | <...> | <...> |
| observability | 日志 / 指标 / 告警 / 可运维性 | 否 | <...> | <...> |
| test-infra | 测试基础设施 / 基准 / 变异 | 否 | <...> | <...> |
| docs-only | 纯文档 / 注释 / 文案 | 否 | <...> | <...> |
| typo-only | 纯拼写 / 格式修正 | 否 | <...> | <...> |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | <...> | <...> |

## 3. 档位判定

- 计算档位: `<运行 scripts/risk_profile.py classify 后填写>`
- 声明档位: `light`
- 一致: `<true / false>`
- 升级理由: `—`

> `计算档位` 由 `python3 scripts/risk_profile.py check --change-dir <dir>` 复算；声明档位不得低于计算档位。
> 声明高于计算档位（更保守）时，`升级理由` 必填。

## 4. 必留产物与门禁

> 本表供人读；机器核对以 `openspec/ext/risk-profiles.json` 的 required_artifacts / required_gates 为准。

| 项 | 类型 | 必需 | 落点 | 状态 |
|----|------|------|------|------|
| G0 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G2 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G3 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G4 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| G5 | gate | yes | workpad 门禁记录 | `<pending / pass>` |
| 相关测试 | artifact | yes | `evidence/test-results.md` | `<pending / pass>` |

## 5. 不可走轻量路线的理由（声明 light 时必填）

- <若存在任一硬信号、证据未知、或无法证明影响面有限，写在这里并改为 standard / high；没有则写 N/A + 理由>

## 6. 升级触发条件

- <什么信号出现时本变更必须从当前档位升级；例如新增权限判断、新增数据迁移、接口不兼容>
