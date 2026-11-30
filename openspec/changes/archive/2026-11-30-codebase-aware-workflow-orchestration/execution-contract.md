# Execution Contract: codebase-aware-workflow-orchestration

- **Title**: 项目认知、CodeGraph 生命周期与复用优先工作流
- **What it delivers**: 项目画像/架构画像/资产地图、CodeGraph 生命周期、复用分析、上下文注入、阶段门禁
- **Blocked by**: 无（关键输入已齐备；完整六阶段 E2E 为 T09）
- **Status**: in-progress
- **attempt**: 1
- **Acceptance criteria**: CB01–CB15 逐条有证据；`verify all` 无本 change 引入的 FAIL

## W0 走通骨架（必做）

- 目标：在 Java 样例上跑通 `targetctl profile` → `flow_gate phase --phase 1` → 真实单任务 E2E。
- 证据：`.openspec/project-profile.json`、`architecture-profile.json`、`code-assets.json`、
  `evidence/reuse-analysis.json`、`evidence/e2e-java/summary.json`。
- 状态：done（真实 E2E PASS；完整六阶段链路待 T09）。
- **DoD 层**: L3（端到端：画像→阶段门禁→真实模型候选与测试）

## 任务契约（摘要）

| ticket | owner | 交付 | 门禁 |
|---|---|---|---|
| T02 | engineering-software-architect | CodeGraph lifecycle | V1-R2-1/2 |
| T03 | engineering-software-architect | project discovery/profile | V1-R1-1/2 |
| T04 | engineering-software-architect | architecture/conventions | V1-R3-1/2,V1-R4-1 |
| T05 | engineering-backend-architect | code assets/reuse | V1-R5-1,V1-R6-1/2 |
| T06 | engineering-backend-architect | context injection | V1-R8-1 |
| T07 | agents-orchestrator | gate wiring | V1-R7-1,V1-R9-1 |
| T08 | testing-integration | real E2E slice | V1-R14-1 |
| T09 | testing-integration | full six-phase chain | V1-R14-1（pending） |
| T10 | independent-reviewer | independent acceptance | V1-R15-1（pending） |
