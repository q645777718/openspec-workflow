# Acceptance Report: unified-human-decision-orchestration

**结论（总）**: 实现层确定性验收 PASS；真实宿主 UI 与非开发会话独立验收 **NOT_EVALUATED**；**不得**据此宣布正式发布 PASS。

## 验收矩阵

| ID | 验收条款 | 源码位置 | 主流程入口 | 已有/新增证据 | 正向结果 | 反向结果 | 证据来源 | 结论 |
|----|----------|----------|------------|----------------|----------|----------|----------|------|
| AS-UHD-01 | 专家产生核心决策后宿主主动交互 | `scripts/wf/decision/broker.py` | `decision_ctl request` / worker `request_decision` | test_unified_decision + test_decision_wiring + ZCode 真实弹窗 | 信封含 challenge，状态 PRESENTED；ZCode 原生弹窗完成选择 | 无 challenge 拒绝 | 真实执行（确定性 + ZCode 真实 UI） | PASS（ZCode 真实 UI；其他宿主 NOT_EVALUATED） |
| AS-UHD-02 | 未审批下游不推进 | `scripts/wf/decision/gate.py` | workflow_run / flow_gate / resume | test_pending_decision_stops_before_worker + ZCode smoke status-before | worker 未调用；ZCode smoke status 退出 2 | 未批仍调用 → 抓到 | 真实执行 + ZCode UI | PASS |
| AS-UHD-03 | 用户同意后恢复 | `workflow_run.execute` | 同上 | test_approved_decision_resumes_worker_and_is_in_prompt + ZCode smoke status-after | 恢复且 prompt 含批准；ZCode smoke status 退出 0 | 批准后不恢复 → 抓到 | 真实执行 + ZCode UI | PASS |
| AS-UHD-04 | 用户拒绝执行拒绝分支 | `state.py` / `broker.py` | `decision_ctl respond --action reject` | test_reject_and_research_branches | REJECTED 且阻塞 | 拒绝后执行 → 抓到 | 真实执行 | PASS |
| AS-UHD-05 | 要求重新调研 | `broker.apply_response` | `respond --action research` | test_reject_and_research_branches | RESEARCH_REQUESTED | 当同意 → 抓到 | 真实执行 | PASS |
| AS-UHD-06 | 多专家相同决策不重复 | `broker._find_by_fingerprint` | `decision_ctl request` | test_dedupe_same_request | DEDUPED，1 条 | 重复弹窗 → 抓到 | 真实执行 | PASS |
| AS-UHD-07 | 重启恢复待审批 | `resume.py` / `workflow_ctl.cmd_resume` | `workflow_ctl resume` | test_resume_reports_blocked_for_pending_decisions | 退出 2，保留 pending | 丢失/自动批准 → 抓到 | 真实执行 | PASS |
| AS-UHD-08 | 更换宿主安全恢复 | `resume.ResumePlanner` | `decision_ctl resume-check --restore` | test_pending_is_preserved_and_rehosted | 重呈现，无响应，状态 PRESENTED | 自动批准/提权 → 抓到 | 真实执行（模拟宿主切换） | PASS（真实宿主切换 NOT_EVALUATED） |
| AS-UHD-09 | 宿主交互异常保持阻塞 | `probe.py` / `gate.py` | 任意入口 | test_ci_is_h0 / test_h0_blocks_resume | H0 阻塞 | 异常放行 → 抓到 | 真实执行 | PASS（真实宿主异常 NOT_EVALUATED） |
| AS-UHD-10 | 非法/伪造/重复/失效被拒 | `store.py` / `state.py` / `gate.py` | `respond` | negative-test-results.json | 全部拒绝 | 任一通过 → 抓到 | 真实执行 | PASS |
| AS-UHD-11 | 普通自主决策不弹窗 | `policy.py` | `broker.submit` L1 | test_l1_never_creates_popup | AUTO，无请求 | L1 弹窗 → 抓到 | 真实执行 | PASS |
| AS-UHD-12 | 六阶段强制点主流程覆盖 | `workflow_ctl` / `flow_gate` / `workflow_run` | phase/task/resume | test_decision_wiring + flow_gate tests | 各入口接线 | 任一绕过 → 抓到（接线层） | 真实执行 | PASS（完整六阶段人工走查 NOT_EVALUATED） |
| AS-UHD-13 | 上下文继承与隔离不回归 | `context_governance` 未改语义 | 全量回归 | regression-results.json | 340 tests OK | 私有会话泄漏 → 未发现 | 真实执行 | PASS |
| AS-UHD-14 | 程序化门禁/成本/恢复不回归 | 既有模块 | 全量回归 | regression-results.json | 340 tests OK（skipped=5） | 回归失败 → 未发现 | 真实执行 | PASS |

## 全量回归

- 命令：`python3 -m unittest discover -s tests -p 'test_*.py'`
- 结果：340 tests，OK，skipped=5；退出码 0；耗时约 27.3s；源码 HEAD `b619462` + 本 change 工作区改动。
- Node：`node --test protocol.test.mjs worker.test.mjs` → 25 pass / 0 fail。
- 跳过原因：3 项需真实模型（`OPENSPEC_REAL_MODEL=1`），2 项需 Docker（`OPENSPEC_DOCKER_TESTS=1`）。

## 未完成与阻塞

| 项 | 状态 | 原因 / 需要的动作 |
|----|------|-------------------|
| 非 ZCode 宿主真实 UI | NOT_EVALUATED | 本机未安装/无法操作；需安装后由用户实际选择 |
| ZCode 真实弹窗与用户响应 | NOT_EVALUATED | 本会话未调用真实弹窗（避免阻塞自动执行）；需人类实际完成一次选择 |
| 无开发会话继承的独立验收 | NOT_EVALUATED | 当前会话无法启动真正独立上下文；不得角色切换冒充 |
| 运行时副本同步 | PASS | 已按用户授权同步 `~/.zcode/skills/openspec-sdd` 与 `~/.cursor/skills/sdd`；派生标记 = `bac0f33631d5` |
| Phase 2 QC / Phase 4 独立审查 | NOT_EVALUATED | 未在新上下文由独立裁判执行；不伪造 pass |

## 真实宿主 UI 补充（2026-11-30）

- ZCode 3.8.1：已通过真实 `AskUserQuestion` 弹窗完成一次 L3 选择（同意），审批前 `decision_ctl status` 退出码 2，审批后 0，`decision_ctl verify` verified=true。原始证据见 `evidence/zcode-real-ui/`。
- Cursor 3.27.12：已安装但无 CLI/无法从本会话操作界面 ⇒ NOT_EVALUATED。
- Claude Code / OpenAI Codex / Cline：本机未安装 ⇒ NOT_EVALUATED。
- 该结果只证明 ZCode，不证明其他宿主。

## 仓库校验器结果

- `python3 scripts/verify.py all`：pass=39 fail=0 skip=1，overall=pass（唯一 SKIP = scope）。
- `revision` 已 PASS（运行时副本已同步）；最终哈希刷新后 `workpad` 通过；无 FAIL。
- SKIP = `scope`：本 change 未声明可枚举外部范围权威。
- 其余检查（specs/workpad/reports/clarify/assumptions/trace/intake/coverage/constituent-depth/business-landing/architecture/architecture-fitness/selection/selection-order/fault-derivation/closed-loop/commands/decision/completion）均 PASS。

## 安全边界（独立验收后修正）

已拒绝的具体路径：`agent-mediated` 批准 L3、L3 缺 challenge、非 TTY 的 `terminal` 来源、宿主来源缺 `host-session`、自述 `--identity-verified` 而无 token/verifier、适配器不一致、篡改/重放/过期/哈希漂移。相应负向测试见 `negative-test-results.json`。

**已知边界**：同机攻击者拥有同一文件系统权限时，可自述 `host-mediated` 并读取 challenge；在没有宿主侧签名或 OS 权限分离时无法密码学排除。该边界已在 R7 与 risk-profile 登记，**不得**表述为“已完全防伪”。

## 发布条件判定

冻结契约的强制发布条件**尚未全部满足**：真实宿主 UI、独立验收、QC/审查与运行时副本同步均未完成。因此本报告**不**宣布整体 PASS。
