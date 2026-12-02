# Architecture Fitness: unified-human-decision-orchestration

**Change**: `unified-human-decision-orchestration`
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。
**分级**: 默认 advisory。

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | 核心不得引用宿主专有符号 | R1 | `rg -n "AskUserQuestion|ask_followup_question" scripts/wf/decision/*.py scripts/wf/decision/*/*.py` 仅出现在适配器 | 每次 |
| C2 | 门禁在模型调用前生效 | R5 | `python3 -m unittest tests.test_decision_wiring.DecisionWiringTests.test_pending_decision_stops_before_worker` | 每次 |
| C3 | 证据可检出篡改 | R7 | `python3 -m unittest tests.test_unified_decision.StoreTests` | 每次 |

## 2. QAS fitness

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 未授权不推进 | `python3 -m unittest tests.test_decision_wiring -q` | 每次；断言 worker 未被调用 | evidence/main-wiring-proof.md |
| QAS-2 审批可审计 | `python3 scripts/decision_ctl.py verify --change-dir <dir>` | 每次；verified=true | evidence/negative-test-results.json |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由 |
|------|--------|--------------------------|----------|----------|
| S1 决策层 ↔ 控制器 | 是 | `rg -n "DecisionGate|DecisionBroker" scripts/workflow_ctl.py scripts/workflow_run.py scripts/flow_gate.py` | 命中三入口 | — |
| S2 决策层 ↔ 运行时 | 是 | `rg -n "DECISION_REQUIRED|request_decision" runtime/cline` | 命中 worker/protocol | — |
| S3 决策层 ↔ 恢复 | 是 | `rg -n "ResumePlanner" scripts` | 命中 workflow_ctl/decision_ctl | — |

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| ADR-0005（change 内，待晋升） | 是 | 有 | 有（签名/权限分离、真实 UI 证据） | evidence/adr-0005-unified-human-decision-gate.md |
