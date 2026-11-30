# Design: unified-human-decision-orchestration

## 0. 设计决策

| ID | 决策 | 理由 | 备选与放弃 |
|----|------|------|------------|
| D1 | 决策层独立于宿主，核心只依赖 SPI | 满足宿主无关与可插拔；避免适配逻辑散落 | 直接在专家提示词写宿主工具 ⇒ 不可验证、不可扩展 |
| D2 | 决策记录以签名 + 哈希链证据存储 | 可检出篡改/截断；审计可复算 | 纯 JSON 字段 ⇒ 无法防篡改 |
| D3 | 强制暂停由 Decision Gate 程序化执行 | 宿主不弹窗也不能放行 | 仅靠提示词 ⇒ 已实证失效 |
| D4 | L3 绑定输入/门禁哈希 | 规约或输入变化后旧批准不得沿用 | 只按决策 ID ⇒ 漂移后复用 |
| D5 | 宿主原生交互由宿主模型/桥执行，控制器写信封 | Python 子进程不能打开宿主 UI | 伪称子进程弹窗 ⇒ 证据造假 |
| D6 | 信任来源分级（host-native / host-mediated / terminal / agent-mediated） | 区分真实宿主响应与 Agent 自述 | 单一 `approved=true` ⇒ 可伪造 |
| D7 | 未配置 change 保持兼容但显式 unconfigured | 不破坏历史 change；不静默降级 | 默认全量强制 ⇒ 历史变更被无意义阻塞 |

## 1. 组件

1. **Decision Policy Engine**：读取数据化矩阵，按类型 + 上下文（风险/冲突/授权）判 L1/L2/L3；显式覆盖只能更严。
2. **Decision Broker**：创建、去重、合并、排序、呈现、响应、过期、取消、失效、消费。
3. **Host Interaction SPI**：`probe / present / collect` 三方法；信封为唯一跨界格式。
4. **Host Adapter Registry**：内置 P0/P1 适配器 + 自定义注册；按宿主路由。
5. **Capability Probe**：环境/进程/安装标记 + 真实版本命令；无标记不声称 H2/H3。
6. **Decision State Machine**：PENDING→PRESENTED→APPROVED/REJECTED/RESEARCH_REQUESTED/COMMENTED→APPLIED；可 EXPIRED/CANCELLED/INVALIDATED。
7. **Decision Evidence Store**：每请求签名记录 + 追加事件链 + 计数/头锚定。
8. **Workflow Resume**：待审批保留、宿主切换重呈现、H0 阻塞。
9. **Decision Gate**：阶段/任务/恢复入口的 fail-closed 检查。

## 2. 请求协议

字段：`decision_id / run_id / change_id / phase / task_id / expert_role / decision_type / decision_level / title / question / options / recommended_option / recommendation_reason / tradeoffs / risks / evidence_refs / affected_tasks / input_hash / gate_hash / status`。选项含 `option_id / label / description / tradeoffs / risks / is_recommended`。推荐项不自动生效。

## 3. 宿主交互协议

适配器写 `<change>/.decisions/inbox/<id>.request.json`（信封），含 challenge、原生工具名、回复命令。宿主执行原生交互后：

- ZCode：宿主模型调用结构化提问工具，用户选择后以 `native-tool` 写回；
- Cline：宿主模型调用追问工具；
- Cursor/Claude Code/Codex：结构化聊天后以 `host-mediated` 写回；
- 终端：直接以 `terminal` 写回；
- CI/H0：不提供交互，保持阻塞。

写回必须回显 challenge；`native-tool`/`host-bridge` 必须带 host-session；响应适配器必须与呈现适配器一致。

## 4. 能力探测

标记来源：环境变量、父进程链、宿主配置/扩展目录、可执行文件版本。ZCode=H3（结构化提问）；Cline=H2（追问工具，实际可用性按宿主）；Cursor/Claude Code/Codex=H1（无模型可调用的结构化提问工具，不虚构）；终端=有 TTY 时 H1；CI=H0；未知=有 TTY H1 否则 H0。

## 5. 状态与恢复

状态迁移表硬编码；终态不可逆。恢复时：待审批不自动批准；宿主切换按当前能力重呈现；H0 阻塞；已批准记录保留，但门禁继续校验适配器与哈希。

## 6. 审计与交接

证据存储记录决策请求、响应、状态迁移、challenge、适配器、哈希、时间。专家交接只带已批准决策的结构化摘要（类型/等级/结论/理由/证据引用/哈希），不带私有会话。

## 7. 接线

- 专家入口：模型调用前检查门禁；运行时返回决策请求时持久化并阻塞，不写候选。
- 主控制器：任务派发前检查；恢复时先报告阻塞并重呈现。
- 阶段门禁：phase/dispatch/task-done/done 检查。
- 运行时：新增请求决策工具与 DECISION_REQUIRED 状态。

## 8. DEEPENING（依赖四类 / replace-don't-layer）

- 依赖：策略矩阵、宿主适配器、证据存储、状态机。四者通过窄接口组合，不互相穿透。
- 替换：旧 `approval-gate-bootstrap` 的静态宿主表被新探测器替代（保留档案复用）；不叠加第二套审批状态。
- 禁止：在专家提示词写宿主分支；在业务模块判断宿主名。


## 9. 业务落地支撑（机制如何支撑）

| 业务结果 | 机制如何支撑 | 验收映射 |
|----------|--------------|----------|
| 核心决策真实授权 | 判级 → 持久化 → 宿主交互 → 校验 → 恢复 | V4/V5/V7；AS-UHD-01..04 |
| 未授权不推进 | 三入口 fail-closed 门禁 | V5-R5-1/V7-R7-3；AS-UHD-02 |
| 跨宿主可用 | 能力探测 + 适配器注册 | V2；AS-UHD-08/09 |
| 可审计 | 签名 + 哈希链证据 | V7-R7-1；AS-UHD-10 |

## 10. 候选方案

| 候选 | 做法 | 结论 |
|------|------|------|
| A | 独立决策层 + SPI + 程序化门禁 + 证据存储 | 采用 |
| B | 在各专家提示词内直接写宿主弹窗 | 放弃：不可验证、不可插拔、宿主不弹窗即失效 |


## 质量属性 / QAS

| QAS | 刺激 | 响应 | 度量 | 机制 | fitness check |
|-----|------|------|------|------|---------------|
| QAS-1 未授权不推进 | 决策 pending，任务尝试派发 | 拒绝并保持阻塞 | worker 调用次数 0；退出码 2 | Decision Gate fail-closed | `python3 -m unittest tests.test_decision_wiring.DecisionWiringTests.test_pending_decision_stops_before_worker` |
| QAS-2 审批可审计 | 任一决策响应 | 记录可复算 | `decision_ctl verify` verified=true | 签名 + 哈希链 | `python3 scripts/decision_ctl.py verify --change-dir <dir>` |
| QAS-3 跨宿主可用 | 宿主切换 | 重呈现但不自动批准 | pending 保留；无 response | ResumePlanner | `test_pending_is_preserved_and_rehosted` |
