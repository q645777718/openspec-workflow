# 构成深度表: hitl-hard-gate

> **权威**：本文件（design 仅摘要并链接）。
> **主笔**：`engineering-software-architect`；对抗者可攻漏层/错标 shallow（并入验收攻击清单）。
> **与 DEEPENING 正交**：模块接口加深不在本表 fatal；可选「架构加深」行仅作链接。
> **整表 N/A**：本 change 引入新的可执行行为（门禁阻断与退出码）⇒ **不适用整表 N/A**。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A
- **理由**：不适用——新增可执行行为（决策门禁阻断）
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | 阻断时的错误文案、退出码与补救命令是对外契约 | | `tests/test_hitl_hard_gate.py::UnconfiguredTests`、`::ShipTests` | D1 / D2 / D5 / REQ-7 |
| L2 | 领域/业务逻辑 | deep | fail-closed 语义、阶段键归一化、门禁判定顺序 | | `tests/test_hitl_hard_gate.py::MissingDecisionTests`、`::ApprovedTests` | D3 / D4 / REQ-2·3 |
| L3 | 持久化 | deep | 决策记录存储校验与篡改检测是本 change 的信任根 | | `tests/test_hitl_hard_gate.py::TamperTests` | D10 / REQ-6 |
| L4 | 身份/立场 | shallow | 依赖既有 trust/adapter 校验，不新增身份体系；upgrade：接入宿主 UI 证据时补 attestation | upgrade：接入宿主 UI 证据时补 attestation | | |
| L5 | 可观测/运维 | shallow | 阻断时输出 mode / 缺失类型 / 补救命令，未定义指标契约；upgrade：接入 CI 报表再补事件 | upgrade：接入 CI 报表时补结构化事件 | | |
| L6 | 评价/样本 | deep | 归档豁免与新 change 自动初始化是可测判据 | | `tests/test_hitl_hard_gate.py::VerifyDecisionTests::test_archived_exempt`、`::NewChangeAutoInitTests` | D8 / D9 / REQ-4·5 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design 候选方案与取舍节 | | | |
