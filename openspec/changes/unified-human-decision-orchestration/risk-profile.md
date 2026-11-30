# Risk Profile: unified-human-decision-orchestration

**Change**: `unified-human-decision-orchestration`
**声明档位**: `high`
**判定依据**: 触及审批安全、不可逆门禁、跨模块接线、多 Agent 并发与用户可见交互；证据不足不得降级。

## 1. 变更概览

| 项 | 值 |
|----|----|
| 受影响能力数 | 6（决策、审批、控制器、运行时、门禁、恢复） |
| 受影响模块数 | 8+ |
| 是否改变对外接口 | 是（新增命令与运行时状态） |
| 是否改变数据结构 / 迁移 | 是（决策证据存储） |
| 是否触及权限 / 安全 | 是 |
| 是否涉及并发 / 分布式 / 顺序 | 是 |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|-----------|------|----------|------|------|
| authz | 鉴权 / 权限 / 身份 | 是 | 决策信任来源与 L3 限制 | 伪造审批风险 |
| security | 安全边界 / 密钥 / 加密 | 是 | 证据签名/HMAC、challenge、哈希链 | 篡改与重放 |
| data-migration | 数据迁移 | 否 | 无数据库迁移 | — |
| irreversible | 不可逆操作 | 是 | 决策门禁阻止未授权推进 | 误放行不可逆 |
| pii | 隐私数据 | 否 | 不采集用户隐私 | — |
| payment | 支付 / 计费 | 是 | 预算提升为 L3 | 成本失控 |
| public-api-compat | 对外接口兼容 | 是 | 新增决策命令/状态 | 旧调用兼容 |
| concurrency-distributed | 并发 / 分布式 / 一致性 | 是 | 多专家同时决策、去重/排序 | 重复弹窗/重复推进 |
| infra-runtime | 基础设施 / 运行时 | 是 | 控制器/运行时接线 | 绕过风险 |
| cross-module | 跨模块联动 | 是 | 决策层接入六阶段 | 遗漏接线 |
| user-facing | 用户可见行为 | 是 | 原生交互/降级 | 体验与误操作 |
| observability | 日志 / 指标 / 审计 | 是 | 证据存储/事件链 | 审计缺失 |
| test-infra | 测试基础设施 | 是 | 新增测试夹具 | 回归盲区 |
| docs-only | 纯文档 | 否 | 有代码 | — |
| typo-only | 纯拼写 | 否 | — | — |
| isolated-util | 孤立工具 | 否 | 跨模块 | — |

## 3. 档位判定

- 计算档位: high（安全/不可逆/并发/跨模块命中）
- 声明档位: high
- 一致: true
- 升级理由: 已取最高档

## 4. 必留产物与门禁

| 项 | 类型 | 必需 | 落点 | 状态 |
|----|------|------|------|------|
| G0 | gate | yes | workpad 门禁记录 | blocked（人类对齐未独立完成） |
| G2 | gate | yes | workpad 门禁记录 | blocked（QC 未独立执行） |
| G3 | gate | yes | workpad 门禁记录 | blocked（实现已做，证据待独立验收） |
| G4 | gate | yes | workpad 门禁记录 | blocked（审查未独立执行） |
| G5 | gate | yes | workpad 门禁记录 | blocked（归档未执行） |
| 相关测试 | artifact | yes | evidence/regression-results.json | pass（本地全量） |

## 5. 不可走轻量路线的理由

安全、不可逆、跨模块与并发信号均命中；且真实宿主 UI 与独立验收受环境限制，必须保留 high 档并显式登记 NOT_EVALUATED。
