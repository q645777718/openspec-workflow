# Risk Profile: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**声明档位**: `high`
**判定依据**: decision store 重签、身份验证、归档证据对账均触及安全与不可逆证据链。

## 1. 变更概览

| 项 | 值 |
|----|----|
| 受影响能力数 | 3 |
| 受影响模块数 | 4 |
| 是否改变对外接口 | 是（新增 decision_ctl resign / verify.py archive） |
| 是否改变数据结构 / 迁移 | 是（decision store 重签/挑战回填） |
| 是否触及权限 / 安全 | 是（签名/身份/挑战） |
| 是否涉及并发 / 分布式 / 顺序 | 否 |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|-----------|------|----------|------|------|
| authz | 鉴权 / 权限 / 身份 / 访问控制 | 是 | 无记忆子代理与身份验证 | 必须 fail closed |
| security | 安全边界 / 密钥 / 加密 / 注入面 | 是 | decision key 与 challenge | 未签名/错挑战必须拒绝 |
| data-migration | 数据迁移 / 表结构 / 回填 / 双写 | 是 | 旧 decision store 重签与挑战回填 | 迁移前哈希必须校验 |
| irreversible | 不可逆操作 | 是 | 重签/归档证据 | 保留备份与迁移证据 |
| pii | 隐私数据 | 否 | 无 PII | — |
| payment | 支付/计费 | 否 | 无 | — |
| public-api-compat | 对外接口/兼容 | 是 | 新增 CLI 子命令 | 旧入口保持 |
| concurrency-distributed | 并发/分布式 | 否 | 单进程 CLI | — |
| infra-runtime | 基础设施/运行时 | 否 | 本地文件 | — |
| cross-module | 跨模块/跨能力 | 是 | decision/verify/模板/文档 | 接线遗漏会留旁路 |
| user-facing | 用户可见行为 | 是 | 弹窗授权 | 需真实用户响应 |
| observability | 日志/指标/告警 | 是 | 迁移/验证输出 | 可诊断 |
| test-infra | 测试基础设施 | 是 | 579 tests | 可复跑 |
| docs-only | 纯文档 | 否 | 含代码 | — |
| typo-only | 纯拼写 | 否 | — | — |
| isolated-util | 孤立工具 | 否 | 跨入口 | — |

## 3. 档位判定

- 计算档位: `high`
- 声明档位: `high`
- 一致: `true`
- 升级理由: `—`

## 4. 必留产物与门禁

| 项 | 类型 | 必需 | 落点 | 状态 |
|----|------|------|------|------|
| G0/G2/G3/G4/G5 | gate | yes | workpad | pending |
| 迁移证据 | artifact | yes | `evidence/a09-decision-resign.json` | recorded |
| 对账证据 | artifact | yes | `evidence/a09-supersession.json` | recorded |
| 测试证据 | artifact | yes | `evidence/test-results.md` | recorded |

## 5. 不可走轻量路线的理由

- 签名/身份/证据链为硬信号，声明 high。

## 6. 升级触发条件

- 若引入跨进程 decision store 或远端身份提供方，重新评估威胁模型。
