# Risk Profile: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**声明档位**: `high`
**判定依据**: 同时命中鉴权/安全、计费、并发幂等、不可逆门禁与对外 CLI 契约；且证据涉及真实执行链与恢复路径，不能按 light/standard 简化。

## 1. 变更概览

| 项 | 值 |
|----|----|
| 受影响能力数 | 6（成本治理 / 审计证据 / 强制门禁 / 复用校验 / 审批边界 / 上下文隔离） |
| 受影响模块数 | 8（workflow_ctl / workflow_run / wf.audit / code_assets / requirements / flow_gate / context_governance / wf.decision） |
| 是否改变对外接口 | 是（`workflow_ctl verify` 退出码与 JSON 语义收紧；`strategy_for` 优先级） |
| 是否改变数据结构 / 迁移 | 是（成本账本条目新增 price/estimate/source；证据索引必需文件集合） |
| 是否触及权限 / 安全 | 是（审批凭据、密钥读取、门禁配置豁免） |
| 是否涉及并发 / 分布式 / 顺序 | 是（预算预留竞争、恢复重放、崩溃点幂等） |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|-----------|------|----------|------|------|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 是 | `scripts/wf/decision/policy.py` trust 分级；`templates/approval-profile.json` `identity_verified=false` | 审批身份不可伪造性需明确威胁模型 |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 是 | `scripts/wf/requirements.py` HMAC key（`key_from_env`）；`.flow/` 凭据目录 | 同机同权限可读风险 |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 是 | `scripts/wf/audit.py` CostLedger `entries[]` 结构扩展 | 旧账本需兼容读取 |
| irreversible | 不可逆操作（删除 / 覆盖 / 发布 / 资金） | 是 | `scripts/flow_gate.py` gate FAIL 阻断阶段；`merge`/`done` | 门禁误放行不可逆 |
| pii | 隐私数据 / 个人敏感信息 | 否 | 账本仅记 token/cost/usage 摘要，`redact()` 生效 | — |
| payment | 支付 / 计费 / 对账 | 是 | `CostLedger.reserve/commit/verify`；`workflow_run.py` 传 `0.0` | 成本超限可被放过 |
| public-api-compat | 对外接口 / 契约兼容性 | 是 | `workflow_ctl verify` 退出码 0/1；JSON `verified/problems` | 收紧后旧脚本需按新语义 |
| concurrency-distributed | 并发 / 分布式 / 一致性 / 顺序 / 幂等 | 是 | `file_lock` 保护 reserve/commit；恢复入口重放 | 竞争/重放导致超预算或双记账 |
| infra-runtime | 基础设施 / 运行时 / 部署拓扑 | 是 | Cline runtime（Node）、CodeGraph 生命周期、宿主弹窗 | 缺环境项需 NOT_EVALUATED |
| cross-module | 跨模块 / 跨能力联动 | 是 | flow_gate 调 requirements/decision/codebase-aware/context | 接线遗漏会形成绕过路径 |
| user-facing | 用户可见行为 / 交互变化 | 是 | /sdd 入口默认能力；宿主审批弹窗 | 用户可见流程变化 |
| observability | 日志 / 指标 / 告警 / 可运维性 | 是 | `audit.jsonl` 哈希链、`evidence.json` | 证据链完整性 |
| test-infra | 测试基础设施 / 基准 / 变异 | 是 | `tests/` 定向 + 反向样本；需 pytest | 回归可复跑 |
| docs-only | 纯文档 / 注释 / 文案 | 否 | 本次含源码修复 | — |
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
| G0 | gate | yes | workpad 门禁记录 | pending |
| G2 | gate | yes | workpad 门禁记录 | pending |
| G3 | gate | yes | workpad 门禁记录 | pending |
| G4 | gate | yes | workpad 门禁记录 | pending |
| G5 | gate | yes | workpad 门禁记录 | pending |
| 相关测试 | artifact | yes | `evidence/test-results.md` | pending |

## 5. 不可走轻量路线的理由（声明 light 时必填）

- N/A：声明 high，不走轻量路线。

## 6. 升级触发条件

- 若新增真实远端宿主动作、引入真实支付账单 API、或扩大到数据迁移范围，需重新评估并保持 high。
