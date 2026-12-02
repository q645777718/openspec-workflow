# Proposal: unified-human-decision-orchestration

## 为什么

现有工作流只在 `/sdd` 首次启动时写审批档案（`approval-gate-bootstrap`），专家运行中遇到核心决策（范围、验收、架构选型、预算、不可逆发布）时没有统一的「暂停 → 宿主原生交互 → 真实授权 → 恢复」机制。AGENTS.md / SKILL.md 的自然语言提示不能保证执行：宿主 Agent 不弹窗时，任务仍会继续。结果是核心人工决策在聊天里丢失，或被 Agent 自述的 JSON 冒充。

## 目标

1. 建立宿主无关的统一决策层：Policy Engine、Broker、Host Interaction SPI、Adapter Registry、Capability Probe、State Machine、Evidence Store、Workflow Resume、Decision Gate。
2. 覆盖六阶段与全部专家：建立 20 类决策的触发点矩阵（L1/L2/L3），L3 不可绕过。
3. 真实接入主控制器、专家执行入口、Cline Runtime 与恢复入口；宿主不弹窗时任务保持阻塞。
4. 首批适配并验证 ZCode / Cursor / Claude Code / Codex / Cline；能力不足时显式降级；H0 阻塞；不虚构工具。
5. 建立可复跑的正反向测试、故障注入、安全测试与逐宿主能力矩阵；无真实宿主 UI 证据一律 NOT_EVALUATED。

## 范围（源条目 → 本 change 覆盖）

| 源条目 | 内容 | 覆盖 | 落点 |
|--------|------|------|------|
| S1 | 宿主能力调研矩阵 | 是 | evidence/host-capability-matrix.md |
| S2 | 统一人工决策架构设计 | 是 | design.md、architecture.md |
| S3 | 全阶段全专家决策触发点矩阵 | 是 | templates/decision-matrix.json、evidence/decision-trigger-matrix.md |
| S4 | Host Interaction SPI 与适配器实现 | 是 | design.md §3、T02 |
| S5 | 能力探测与路由 | 是 | design.md §4、T02 |
| S6 | 决策状态机与恢复 | 是 | design.md §5、T03 |
| S7 | 审批审计与上下文交接 | 是 | design.md §6、T03 |
| S8 | 主流程接线证明 | 是 | evidence/main-wiring-proof.md |
| S9 | 正反向与故障注入证据 | 是 | evidence/negative-test-results.json、evidence/regression-results.json |
| S10 | 各宿主真实交互验收报告 | 部分 | evidence/host-capability-matrix.md（ZCode 本会话可探测；其他宿主 NOT_EVALUATED） |
| S11 | 正式全量回归报告 | 是 | evidence/regression-results.json |
| S12 | 无开发会话继承的独立验收报告 | 否 | 本会话无法启动真正独立上下文；按 NOT_EVALUATED 记录（见 evidence/acceptance-report.md） |
| S13 | 复用 approval-gate-bootstrap，独立 change | 是 | 本 change 增量复用其审批档案与身份策略 |
| S14 | 禁止虚构宿主 API / 静默降级 / 自动批准 | 是 | spec R2/R7、测试 |
| S15 | 新增验收编号不与 A01–A12 冲突 | 是 | 使用 AS-UHD-* 与 V*-R*-*（见验收样本） |

## 非目标

- 不替换 OpenSpec 六阶段主流程与既有程序化门禁。
- 不实现宿主服务端插件；宿主原生交互仍由宿主模型/桥执行。
- 不提供密码学意义上的「同机 Agent 无法伪造」保证；提供 HMAC/身份验证接口与同机边界登记（见 risk-profile）。
- 不把真实用户审批自动化；没有人类响应时保持阻塞。

## 验收

- 决策请求字段完整；推荐方案不自动生效。
- 未审批时下游任务与阶段门禁均被阻塞；批准后恢复；拒绝/重新调研走对应分支。
- 去重、合并、排序、超时、失效、宿主切换恢复有测试。
- 伪造/篡改/重复/过期/跨任务复用/哈希漂移均被拒绝。
- 六阶段与全部 L3 决策点有接线证明（测试夹具 main 入口）。
- 全量回归通过；真实宿主 UI 未验证项标 NOT_EVALUATED。

## Out of Scope（显式）

| 条目 | 理由 | 触发条件 |
|------|------|----------|
| S12 真正独立的验收 Agent | 当前宿主会话无法启动无继承的新上下文；不冒充独立验收 | 下次具备独立会话/独立 agent 运行时 |
| 非 ZCode 宿主的真实 UI 证据 | 本机未安装/无法操作其界面 | 安装并可实际操作对应宿主时 |
| 密码学同机防伪 | 同用户 shell 可读写密钥；需 OS 级权限分离或宿主侧签名 | 引入宿主侧签名/HMAC 注入时 |
