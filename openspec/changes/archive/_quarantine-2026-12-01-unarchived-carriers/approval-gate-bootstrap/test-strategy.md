# Test Strategy: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**Owner**: `testing-integration`
**范围权威**: `acceptance-samples.md` + `equivalence-inventory.md`

## 1. 风险分层与依据

| 风险项 | 层级 | 依据 |
|---|---|---|
| 宿主误判导致无弹窗 | 高 | 启动路径直接决定审批通道 |
| Agent 自批/冒名 | 高 | reviewer/identity 边界 |
| 身份 token 重放/过期 | 高 | 审批不可抵赖 |
| profile 失效/宿主变化 | 中 | 后续 gate 依赖 |
| fallback 被写成已弹窗 | 高 | 声明真实性 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|---|---|---|
| 高 | L2 | gate/bootstrap/identity 集成测试 |
| 中 | L1 | profile 状态与复用单元测试 |
| 低 | L1 | host 输出格式 |

## 3. 功能测试范围

覆盖 AS-BOOT-1/2/3、AS-ID-1、AS-REUSE-1；不测真实 OIDC/GitHub 服务端（通过 command 适配器）。

## 4. 非功能测试范围

| 类别 | 是否适用 | 范围与方法 |
|---|---|---|
| 性能 | 否 | 启动一次性，无性能预算 |
| 安全 | 是 | HMAC 错签/过期/重放/reviewer=runner 失败关闭 |
| a11y | 否 | 无 UI 实现（弹窗由宿主提供） |
| 契约 | 是 | profile/identity token 字段形状 |
| 故障注入 | 是 | 缺 profile、宿主变化、CI 无人类 |

## 4′. 结构性风险 → 用例 → 断言

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |
|---|---|---|---|---|---|---|---|
| S1 | 时间边界（截止前/恰好/后） | 触发：身份 token 过期时间 | 过期 token decide | 返回 BLOCKED，不记录决定 | L1 | unittest | AS-ID-1 |
| S2 | 跨节点乱序 | 未触发：串行门禁，无消息 | N/A | N/A | L1 | unittest | AS-BOOT-1 |
| S3 | 重复投递与并发 | 触发：nonce 重放 | 同 token 二次 decide | 第二次 BLOCKED | L1 | unittest | AS-ID-1 |
| S4 | 部分成功后崩溃/重放 | 未触发：无事务双写 | N/A | N/A | L1 | unittest | AS-BOOT-1 |
| S5 | 极端负载与恢复 | 未触发：无批量任务 | N/A | N/A | L1 | unittest | AS-BOOT-1 |
| S6 | 依赖变慢或断连 | 未触发：无外部服务 | N/A | N/A | L1 | unittest | AS-BOOT-1 |
| S7 | 多实例共享状态 | 未触发：单写者 append | N/A | N/A | L1 | unittest | AS-BOOT-1 |

## 4″. 反向验证

| 风险 | 反向注入 | 结果 | 结论 |
|---|---|---|---|
| 无 profile | 删除 profile 后 gate | BLOCKED | 抓住 |
| 伪造身份 | 错签 token | BLOCKED | 抓住 |
| 重放 | 同 token 二次 | BLOCKED | 抓住 |
