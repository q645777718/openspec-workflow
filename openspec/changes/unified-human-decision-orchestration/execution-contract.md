# Execution Contract: unified-human-decision-orchestration

**Change**: `unified-human-decision-orchestration`
**Status**: in-progress
**Owner**: `engineering-backend-architect`（提交主责）
**输入**: proposal.md、design.md、规约、acceptance-samples.md（双输入）
**范围权威**: Phase 0 对齐记录
**Blocked by（change 级）**: 独立验收与真实宿主 UI（NOT_EVALUATED）
**HITL 载荷**: `APPROVED` / `REVISE`+文档 / `ACCEPT_WITH_RISKS`+风险表 / `BLOCKED`+三段 brief
**角色锁**: Phase 3 禁止静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

> `implement-trace N/A: 不适用` 不成立（本 change 有实现票）；三块按票填写，TDD 红输出未单独留存处如实登记为流程缺口。

## 0. 切片说明

- 串行；按 blocking edges 逐张推进；不允许并行派发。
- 垂直切片：每票贯穿所需层；W0 见下。
- 契约左移：决策协议与 AS 已在 Phase 1 出口同轮给出。

## 1. W0 — Walking Skeleton / Viability Spike

- **Title**: 决策信封最小往返
- **What it delivers**: 请求 → 信封 → 响应 → 门禁判定 的最小端到端
- **Blocked by**: —
- **Status**: done
- **执行者**: `engineering-backend-architect`
- **attempt**: 1
- **DoD 层**: L3
- **落地文件集**: `scripts/wf/decision/broker.py`、`scripts/wf/decision/gate.py`
- **AS refs**: AS-UHD-01, AS-UHD-02
- **Acceptance criteria**:
  - [x] `test_l3_presents_and_pending_blocks` 通过
  - [x] `test_approve_clears_gate_after_response` 通过

> 说明：W0 与 T01/T02 合并交付（同一决策层骨架）。

## 2. T01 — 决策内核

- **Title**: 模型 / 策略 / 状态 / 证据存储
- **What it delivers**: 20 类矩阵、L1/L2/L3、状态机、签名+哈希链证据
- **Blocked by**: —
- **Status**: done
- **执行者**: `engineering-software-architect`
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**: `scripts/wf/decision/model.py`、`policy.py`、`state.py`、`store.py`
- **AS refs**: AS-UHD-10, AS-UHD-11
- **Acceptance criteria**:
  - [x] AS-UHD-10/11 样本通过
  - [x] 边界类适用行有双向样本

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 新增包，无既有调用者；复用审计模块`
- **复用实现**: `scripts/wf/audit.py:80` 复用 `AuditLog` 哈希链；必须新增每请求签名与计数锚定
- **静态图盲区**: `N/A: 无 Spring/消息订阅/DB 迁移`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `tests/test_unified_decision.py`（先写后实现；**红输出未单独留存**，登记为流程缺口）
- **实现后**: `python3 -m unittest tests.test_unified_decision -q` → `Ran 39 tests ... OK`
- **改接口**: `N/A: 新增内部接口`
- **改状态**: 决策存储 `verify()` true

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：决策包 4 模块
- **可读性维护任务**: 独立评审者能否指出「新增决策类型加在哪 / 哪个测试会红」→ 可独立完成（矩阵 + 测试）
- **只能靠原作者讲解**: 否

## 3. T02 — Broker 与宿主适配

- **Title**: 请求生命周期 + SPI/Registry/Probe + P0/P1 适配器
- **What it delivers**: 去重/合并/呈现/响应/过期/失效/信任来源
- **Blocked by**: T01
- **Status**: done
- **执行者**: `engineering-software-architect`
- **attempt**: 1
- **DoD 层**: L2
- **落地文件集**: `scripts/wf/decision/broker.py`、`spi.py`、`probe.py`、`adapters/`
- **AS refs**: AS-UHD-06, AS-UHD-08, AS-UHD-09
- **Acceptance criteria**:
  - [x] 去重/幂等/信任测试通过
  - [x] H0/H1/H3 探测测试通过

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 新增适配器注册表`
- **复用实现**: `eval/intent/runner/intent_gate.py:93` 复用宿主标记探测思路；改为能力分级
- **静态图盲区**: `N/A`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `test_wrong_challenge_rejected` / `test_l3_agent_mediated_trust_denied`
- **实现后**: `python3 -m unittest tests.test_unified_decision -q` → OK
- **改接口**: 新增 SPI 接口；`N/A: 无消费者编译影响`
- **改状态**: 决策状态机迁移测试

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：适配器 5 个 + P1 通用
- **可读性维护任务**: 新增宿主只需实现 SPI 并注册 → 可独立完成
- **只能靠原作者讲解**: 否

## 4. T03 — 门禁与主流程接线

- **Title**: Gate + 控制器/专家入口/恢复/运行时
- **What it delivers**: 未批不调模型；worker 请求决策；阶段门禁；恢复阻塞
- **Blocked by**: T02
- **Status**: done
- **执行者**: `engineering-backend-architect`
- **attempt**: 1
- **DoD 层**: L3
- **落地文件集**: `scripts/workflow_run.py`、`scripts/workflow_ctl.py`、`scripts/flow_gate.py`、`runtime/cline/worker.mjs`
- **AS refs**: AS-UHD-02, AS-UHD-03, AS-UHD-07, AS-UHD-12
- **Acceptance criteria**:
  - [x] 未批 worker 未调用
  - [x] 批准后恢复
  - [x] dispatch 先 FAIL 后 PASS
  - [x] worker request_decision → DECISION_REQUIRED

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 既有入口已知`
- **复用实现**: `scripts/workflow_run.py:361` 复用 preflight；新增门禁在调用前
- **静态图盲区**: 运行时协议扩展 → `protocol.test.mjs`/`worker.test.mjs` 补证

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `test_pending_decision_stops_before_worker`
- **实现后**: `python3 -m unittest tests.test_decision_wiring -q` → `Ran 5 tests ... OK`
- **改接口**: 运行时新增 `DECISION_REQUIRED`；`worker.test.mjs` 通过
- **改状态**: 决策 APPROVED→APPLIED 消费测试

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：四入口检查
- **可读性维护任务**: 新增门禁入口只需调用 `DecisionGate.require_clear` → 可独立完成
- **只能靠原作者讲解**: 否

## 5. T04 — CLI 与校验器

- **Title**: decision_ctl + verify.py 入口
- **Blocked by**: T03
- **Status**: done
- **执行者**: `engineering-backend-architect`
- **attempt**: 1
- **DoD 层**: L2
- **落地文件集**: `scripts/decision_ctl.py`、`scripts/verify.py`
- **AS refs**: AS-UHD-08, AS-UHD-10
- **Acceptance criteria**:
  - [x] CLI 阻塞/批准退出码
  - [x] commands 43/43、decision PASS

#### 改前读路径（必填）

- **CodeGraph**: `N/A: 新 CLI`
- **复用实现**: `scripts/workflow_ctl.py` 子命令风格
- **静态图盲区**: `N/A`

#### 改中走真实入口（必填）

- **失败用例（调用方）**: `CliTests.test_cli_blocked_until_approved`
- **实现后**: `python3 scripts/verify.py commands --json` → PASS
- **改接口**: 新 CLI
- **改状态**: `decision_ctl verify` → true

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**: 漏掉：无；新增：CLI 与 verify 子命令
- **可读性维护任务**: 可独立完成
- **只能靠原作者讲解**: 否

## 6. T05 — 测试与证据

- **Title**: 单元/集成/负向/回归证据
- **Blocked by**: T01–T04
- **Status**: review
- **执行者**: `testing-integration`
- **attempt**: 1
- **DoD 层**: L3
- **落地文件集**: `tests/test_unified_decision.py`、`tests/test_decision_wiring.py`、`evidence/`
- **AS refs**: AS-UHD-13, AS-UHD-14
- **Acceptance criteria**:
  - [x] 338 tests OK
  - [x] 负向攻击 13/14 有测试；ATK-14 独立验收 NOT_EVALUATED

## 7. 闭环门闩 ticket

- **Title**: 跨 seam 闭环（控制器 ↔ 运行时 ↔ 决策层）
- **Status**: done（合并进 T03）
- **执行者**: `testing-integration`
- **AS refs**: AS-UHD-12
- **Acceptance criteria**:
  - [x] 三入口 hop 由集成测试覆盖
  - [ ] `verify.py closed-loop` 需闭环节点表（本 change 未单独产出 ⇒ 登记缺口）

## 8. 集成与验收

- [x] W0 先于功能票完成（与 T01/T02 合并）
- [ ] 闭环门闩入台账（缺口已登记）
- [x] Non-Goals 未误完成
- [x] 边界类 R↔E 差集为空（coverage-matrix）
- [x] 每个高优先级 QAS 有 fitness check
- [x] Pass-state：每张 done 票有命令+输出
- [x] Maker ≠ Checker：未自填 verified
- [x] WIP=1
- [ ] workpad 含联调迭代槽（N/A：无联调）
