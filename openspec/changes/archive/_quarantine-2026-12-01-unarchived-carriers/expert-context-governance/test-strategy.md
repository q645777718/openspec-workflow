# Test Strategy: expert-context-governance

## 1. 风险清单

| 风险 | 层级 | 说明 |
|---|---|---|
| 实现者私有上下文泄漏给评审 | 高 | 评审必须新上下文；会话消息不得跨专家 |
| 上游决策/约束在交接时丢失 | 高 | handoff 必填字段与完整性校验 |
| 越权读取其他任务/评审草稿 | 高 | 角色允许清单 + worker 读清单 |
| SESSION_RESUME 被错配复用 | 高 | task/owner/version/input hash/gate hash 全匹配 |
| 仅靠提示词实现隔离 | 高 | 控制器侧强制过滤、拒绝与检测 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|---|---|---|
| 高 | L1 + L2 | 策略/完整性/污染/权限单元测试 + 控制器与 worker 集成测试 |
| 中 | L1 | 预算裁剪与溯源字段 |
| 低 | L1 | 策略选择默认值 |

## 3. 功能测试范围

覆盖四种策略（ARTIFACT_ONLY / SESSION_RESUME / SELECTIVE_CONTEXT / FRESH_CONTEXT）、
handoff 完整性、污染检测、越权读取拒绝、Session 恢复校验、预算与溯源。真实多 Agent
正反向测试由 `scripts/context_governance_e2e.py` 执行。

## 4. 非功能测试范围

| 类别 | 是否适用 | 范围与方法 |
|---|---|---|
| 性能 | 是 | Token 预算上限与裁剪顺序；超预算拒绝而非静默丢失决策 |
| 安全 | 是 | 越权读取/污染标记/SESSION_RESUME 错配全部失败关闭 |
| a11y | 否 | 无 UI |
| 契约 | 是 | worker protocol context 字段与 provenance 形状 |
| 故障注入 | 是 | 缺 handoff、损坏 session、输入漂移、预算超限 |
| 可运维性 | 是 | provenance/audit 可追溯 source 哈希与 session id |

## 4′. 结构性风险 → 用例 → 断言

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 | 环境 / 工具 | 绑定 AS-id |
|---|---|---|---|---|---|---|---|
| S1 | 时间边界 | 未触发：无时间窗 | N/A | N/A | L1 | unittest | AS-CTX-1 |
| S2 | 跨节点乱序 | 触发：上游 handoff 依赖顺序 | 依赖顺序错配 | 拒绝并给出缺失依赖 | L1 | unittest | AS-CTX-2 |
| S3 | 重复投递/并发 | 未触发：串行派发 | N/A | N/A | L1 | unittest | AS-CTX-1 |
| S4 | 部分成功后崩溃 | 触发：session 记录损坏 | 损坏 session 恢复 | 拒绝恢复 | L1 | unittest | AS-CTX-4 |
| S5 | 极端负载 | 触发：超 token 预算 | 超预算组装 | 拒绝，不丢决策 | L1 | unittest | AS-CTX-3 |
| S6 | 依赖变慢/断连 | 未触发：无外部服务 | N/A | N/A | L1 | unittest | AS-CTX-1 |
| S7 | 多实例共享状态 | 未触发：单写者 | N/A | N/A | L1 | unittest | AS-CTX-1 |

## 4″. 反向验证

| 风险 | 反向注入 | 结果 | 结论 |
|---|---|---|---|
| 评审获得实现者会话 | 在 fresh 策略注入 session | 拒绝 | 抓住 |
| handoff 丢失决策 | 删除 decisions 字段 | 拒绝 | 抓住 |
| 越权读取 | reviewer 请求 implementer_session | 拒绝 | 抓住 |
| session 错配 | 改 input hash | 拒绝恢复 | 抓住 |
