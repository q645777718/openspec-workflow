# Risk Profile: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**声明档位**: `high`
**判定依据**: 同时命中安全/鉴权（可信查询证据、legacy 授权）、对外行为兼容（能力语义收紧）、数据迁移（新增登记与证据存储）；证据必须来自真实执行入口，不能按 light/standard 简化。

## 1. 变更概览

| 项 | 值 |
|----|----|
| 受影响能力数 | 4（代码复用证据 / 查询证据 / 强制能力策略 / 门禁接线） |
| 受影响模块数 | 5（wf.code_assets / wf.capabilities / flow_gate / verify / workflow_ctl） |
| 是否改变对外接口 | 是（`verify_applied` 与 codebase-aware 门禁对 NEW 的拒绝语义收紧；新增 `legacy_ctl` 运维命令） |
| 是否改变数据结构 / 迁移 | 是（新增 `.flow/code-assets/*` 与 `openspec/legacy-registry.json`；不删除既有数据） |
| 是否触及权限 / 安全 | 是（查询证据伪造、legacy 自我授权、HMAC 信任边界） |
| 是否涉及并发 / 分布式 / 顺序 | 否（单进程 CLI；证据追加使用文件锁，不作为分布式验收） |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|-----------|------|----------|------|------|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 是 | legacy 例外曾由 change 自声明；现由签名登记按 change/工作区/能力子集授权 | 授权边界必须 fail closed |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 是 | 查询记录 HMAC 签名；分析 JSON 可由调用方编辑 | 伪造/篡改必须被拒；密钥不可用必须拒 |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 是 | 新增证据存储与登记文件；旧分析无记录时行为改变 | 旧 NEW 分析需重新执行真实查询 |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 否 | 本次不执行删除/发布/资金操作 | — |
| pii | 隐私数据 / 个人敏感信息 | 否 | 记录仅含路径/指纹/查询文本/哈希 | — |
| payment | 支付 / 计费 / 对账 | 否 | 不涉及计费 | — |
| public-api-compat | 对外接口 / 契约兼容性 | 是 | `verify_applied` 拒绝原因与 `verify.py reuse-first` 结论收紧；能力解析语义收紧 | 下游必须按 fail closed 处理 |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 否 | 单进程 CLI；追加使用 `fcntl` 文件锁；无跨节点一致性要求 | 不设分布式门禁 |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 否 | 仅标准库 + 本地文件 | — |
| cross-module | 跨模块 / 跨能力联动 | 是 | code_assets → workflow_ctl/flow_gate/verify；capabilities → flow_gate/decision gate | 接线遗漏会留下旁路 |
| user-facing | 用户可见行为 / 交互变化 | 否 | 无 UI；仅 Agent/CI 行为 | — |
| observability | 日志 / 指标 / 告警 / 可运维性 | 是 | 拒绝原因含具体字段；登记可用 `legacy_ctl verify` 核对 | 失败可诊断 |
| test-infra | 测试基础设施 / 基准 / 变异 | 是 | 56 项新测试 + 定向/全量回归 | 可复跑 |
| docs-only | 纯文档 / 注释 / 文案 | 否 | 含源码修复 | — |
| typo-only | 纯拼写 / 格式修正 | 否 | 同上 | — |
| isolated-util | 孤立工具函数且已有等价测试 | 否 | 修改跨入口 | — |

## 3. 档位判定

- 计算档位: `high`
- 声明档位: `high`
- 一致: `true`
- 升级理由: `—`

## 4. 必留产物与门禁

| 项 | 类型 | 必需 | 落点 | 状态 |
|----|------|------|------|------|
| G0 | gate | yes | workpad 门禁记录 | recorded |
| G2 | gate | yes | workpad 门禁记录 | recorded |
| G3 | gate | yes | workpad 门禁记录 | recorded |
| G4 | gate | yes | workpad 门禁记录 | recorded |
| G5 | gate | yes | workpad 门禁记录 | pending（归档时） |
| 相关测试 | artifact | yes | `evidence/test-results.md` | recorded |
| 安全分析 | artifact | yes | `evidence/security-analysis.md` | recorded |
| 兼容说明 | artifact | yes | `evidence/api-compatibility.md` | recorded |
| 迁移说明 | artifact | yes | `evidence/data-migration-plan.md` | recorded |

## 5. 不可走轻量路线的理由（声明 light 时必填）

- N/A：声明 high，不走轻量路线。

## 6. 升级触发条件

- 若引入跨进程/分布式证据存储、真实远端宿主证明、或需要把 HMAC 密钥移出用户可读范围，需重新评估威胁模型并保持 high。
