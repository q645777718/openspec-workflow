# Risk Profile: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**声明档位**: `light`
**判定依据**: 纯规则文档与 rule-packs 配置变更；无对外接口、数据结构、权限、并发或运行时执行路径改动，命中 `docs-only` 信号。

> 档位只决定**并列文档的深度**，不决定是否执行门禁：三档都必须过 G0 / G2 / G3 / G4 / G5。
> 声明 `light` 前必须逐行填写风险信号表；有硬信号或证据不足 ⇒ 不得声明 light。

## 1. 变更概览

| 项 | 值 |
|----|----|
| 受影响能力数 | 1（SDD 工作流规则层） |
| 受影响模块数 | 1（规则包注入） |
| 是否改变对外接口 | 否 |
| 是否改变数据结构 / 迁移 | 否 |
| 是否触及权限 / 安全 | 否 |
| 是否涉及并发 / 分布式 / 顺序 | 否 |

## 2. 风险信号表

> 每一个 signal-id 必须出现且只出现一次；`是否命中` ∈ {是, 否, 未知}。
> 命中或未知时 `证据` 必须给出可核对事实（文件路径 / 命令输出 / 配置键），不得写 `—` / `TODO`。

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|-----------|------|----------|------|------|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 否 | `git diff` 仅文档与配置，无鉴权代码改动 | — |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 否 | 无密钥/加密/输入解析改动 | — |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 否 | 无数据库改动 | — |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 否 | 无删除/发布/资金路径 | — |
| pii | 隐私数据 / 个人敏感信息 | 否 | 不涉及个人数据 | — |
| payment | 支付 / 计费 / 对账 | 否 | 不涉及支付 | — |
| public-api-compat | 对外接口 / 契约兼容性 | 否 | 无对外 API 变更 | — |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 否 | 规则文档无并发执行路径 | — |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 否 | 仅 `runtime-skills` 派生副本同步 | — |
| cross-module | 跨模块 / 跨能力联动 | 否 | 单能力（工作流规则层） | — |
| user-facing | 用户可见行为 / 交互变化 | 否 | 无 UI/交互改动 | — |
| observability | 日志 / 指标 / 告警 / 可运维性 | 否 | 无运行时观测改动 | — |
| test-infra | 测试基础设施 / 基准 / 变异 | 否 | 无测试框架改动 | — |
| docs-only | 纯文档 / 注释 / 文案 | 是 | 改动集：`AGENTS.md`、`WORKFLOW.md`、`docs/glossary.md`、`openspec/ext/rule-packs.json`、`docs/ext/rule-packs.md`、`CURSOR.md`、`runtime-skills/{sdd,workflow-conductor}/SKILL.md` | 规则注入生效面 |
| typo-only | 纯拼写 / 格式修正 | 否 | 非纯拼写修正 | — |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | 无新工具函数 | — |

## 3. 档位判定

- 计算档位: `light`
- 声明档位: `light`
- 一致: `true`
- 升级理由: `—`

> `计算档位` 由 `python3 scripts/risk_profile.py check --change-dir <dir>` 复算；声明档位不得低于计算档位。
> 声明高于计算档位（更保守）时，`升级理由` 必填。

## 4. 必留产物与门禁

> 本表供人读；机器核对以 `openspec/ext/risk-profiles.json` 的 required_artifacts / required_gates 为准。

| 项 | 类型 | 必需 | 落点 | 状态 |
|----|------|------|------|------|
| G0 | gate | yes | workpad 门禁记录 | pass |
| G2 | gate | yes | workpad 门禁记录 | pass |
| G3 | gate | yes | workpad 门禁记录 | pass |
| G4 | gate | yes | workpad 门禁记录 | pass |
| G5 | gate | yes | workpad 门禁记录 | pass |
| 相关测试 | artifact | yes | `evidence/test-results.md` | pass |

## 5. 不可走轻量路线的理由（声明 light 时必填）

- 无硬信号：逐信号表除 `docs-only` 外均为否；改动集不含代码、接口、数据、权限或运行时执行路径。

## 6. 升级触发条件

- 若本变更开始引入可执行门禁逻辑、修改 `verify.py` / `flow_gate.py` 的行为，或改动目标仓运行时代码，则必须升级为 `standard` 并补测试证据。
