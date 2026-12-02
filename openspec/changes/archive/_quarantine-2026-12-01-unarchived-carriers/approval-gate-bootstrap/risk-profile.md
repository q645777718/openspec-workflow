# Risk Profile: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**声明档位**: `high`
**判定依据**: 首次 `/sdd` 启动自动探测宿主、建立审批档案、验证人工弹窗与身份策略；涉及权限/身份、规则层、运行时副本与启动行为。

## 1. 变更概览

| 项 | 值 |
|---|---|
| 受影响能力数 | 3（审批门禁 / 宿主适配 / 身份验证） |
| 受影响模块数 | 5（eval/intent runner、AGENTS、WORKFLOW、templates、runtime-skills） |
| 是否改变对外接口 | 否（新增 CLI 子命令，不破坏既有命令） |
| 是否改变数据结构 / 迁移 | 否（新增 `.flow/approval-profile.json`，不迁移旧数据） |
| 是否触及权限 / 安全 | 是（reviewer 身份、HMAC/OIDC/GitHub 验证、失败关闭） |
| 是否涉及并发 / 分布式 / 顺序 | 否（门禁串行，决定台账 append-only） |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|---|---|---|---|---|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 是 | `eval/intent/runner/identity_verifier.py` 校验 reviewer_id/runner 分离与 request 绑定 | 防止 Agent 自批或冒名批准 |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 是 | HMAC 密钥仅从 `INTENT_GATE_HMAC_SECRET` 读取；token 绑定 request_sha256 + nonce；失败关闭 | 防止伪造/重放审批 |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 否 | 不迁移既有标签/运行数据；只新增 profile 文件 | 无迁移风险 |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 是 | final approve 是不可逆审计决定；`decisions.json` append-only，不覆盖历史 | 误批会污染最终结论 |
| pii | 隐私数据 / 个人敏感信息 | 否 | 只记录 reviewer 显示名与账号 ID（如有）；不记录密钥/令牌/个人信息正文 | 低；身份字段最小化 |
| payment | 支付 / 计费 / 对账 | 否 | 不涉及支付链路 | 无 |
| public-api-compat | 对外接口 / 契约兼容性 | 否 | 新增 `intent_gate.py bootstrap`，既有 `request/decide/status/host` 参数保持兼容 | 无破坏性变更 |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 否 | 门禁串行执行；决定台账单写者追加；nonce 防重放 | 无并发一致性风险 |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 是 | 启动时探测 ZCode/Cursor/Claude/Codex/CI；写 `.flow/approval-profile.json`；运行时技能副本需同步 | 宿主判断错误会导致无弹窗 |
| cross-module | 跨模块 / 跨能力联动 | 是 | 同时改规则文档、执行文档、词汇表、模板、运行时技能、eval runner、tests | 事实多权威落点漂移风险 |
| user-facing | 用户可见行为 / 交互变化 | 是 | 首次 `/sdd` 新增身份确认与弹窗 smoke；非支持宿主走回退 | 用户会被要求确认审批通道 |
| observability | 日志 / 指标 / 告警 / 可运维性 | 是 | `approval-profile.json`、`decisions.json`、`identity-nonces.json` 可追溯 | 审计依赖台账完整性 |
| test-infra | 测试基础设施 / 基准 / 变异 | 是 | 新增宿主矩阵、bootstrap、hmac/command、fallback、first-run 测试 | 测试不足会漏掉宿主差异 |
| docs-only | 纯文档 / 注释 / 文案 | 否 | 含代码、规则、运行时技能变更 | 不是纯文档 |
| typo-only | 纯拼写 / 格式修正 | 否 | 行为与契约变更 | 不是拼写修正 |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | 跨模块、跨规则层，不是孤立工具 | 不适用 |

## 3. 档位判定

- 计算档位: `high`
- 声明档位: `high`
- 一致: `true`
- 升级理由: `—`

## 5. 不可走轻量路线的理由（声明 light 时必填）

- 命中 authz/security/irreversible/infra-runtime/user-facing 等信号，并改规则层与运行时副本；不得声明 light。
