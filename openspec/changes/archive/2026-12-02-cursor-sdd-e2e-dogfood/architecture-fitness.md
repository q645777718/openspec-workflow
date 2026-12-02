# Architecture Fitness: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`

## 1. 架构约束

| ID | 约束 | 来源 | 命令 | 频率 |
|----|------|------|------|------|
| C1 | 未批不得推进 | QAS-1 / R4 | `python3 scripts/flow_gate.py phase --change-dir openspec/changes/cursor-sdd-e2e-dogfood --phase 1` | 每阶段入口 |
| C2 | 台账可复算 | QAS-2 / R1 | `python3 scripts/verify.py workpad --change cursor-sdd-e2e-dogfood` | 每门禁写入后 |
| C3 | 宿主 H1 诚实 | QAS-3 / R5 | `python3 scripts/decision_ctl.py probe --host cursor` | 会话开始 / 审查 |

## 2. QAS fitness

| QAS | 命令 | 频率 / 断言 | 证据 |
|-----|------|-------------|------|
| QAS-1 未批阻断 | `python3 scripts/flow_gate.py phase --change-dir openspec/changes/cursor-sdd-e2e-dogfood --phase 1` | 入口；已批 PASS / 未批 FAIL | evidence/ 后续落盘 |
| QAS-2 证据可复跑 | `python3 scripts/verify.py workpad --change cursor-sdd-e2e-dogfood` | 门禁后；PASS | workpad |
| QAS-3 宿主诚实 | `python3 scripts/decision_ctl.py probe --host cursor` | 会话；level=H1 | 探测 JSON |

## 3. Seam

| Seam | 触发 | 命令 | 输出摘要 | N/A 理由 |
|------|------|------|----------|----------|
| Seam-H1 | N/A | — | — | 不改决策 SPI 实现，仅复用 |
| Seam-Gate | N/A | — | — | 不改阶段入口实现，仅复用 |
| Seam-Evidence | N/A | — | — | 证据落 change 内，无新模块边界 |

## 4. ADR

| 引用 ADR | 可解析 | Consequences | Revisit Triggers | 备注 |
|----------|--------|--------------|------------------|------|
| N/A | N/A | 无 | 无 | 无新难回退决策；本变更不新增 ADR |
