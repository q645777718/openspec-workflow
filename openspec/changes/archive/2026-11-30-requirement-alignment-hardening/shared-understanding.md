# 需求共同理解摘要（v1）

1. **目标**：把需求对齐从提示词变成可恢复、可门禁的工程能力。
2. **已有能力**：CB01–CB15 已完成；decision store/session resume、flow_gate、context governance 可复用。
3. **包含**：访谈状态机、question/assumption/decision 台账、独立对抗、共同理解、G0 入口强制、需求变更失效链、上下文继承、绕过防护、A/B 框架、12 场景、A01–A12 回归。
4. **不包含**：重定义六阶段、并行默认化、伪造宿主/E2E、统计显著性结论。
5. **流程**：Phase 0 访谈 → 对抗 → 共同理解 → G0 → Phase 1 设计 → G2 → 实现 → G4 → 归档。
6. **规则**：A 类问题先查证据；D 类走人工决策；L3 hash-bound；推断不得记为用户确认。
7. **边界**：用户未答 ⇒ 依赖任务 blocked；伪造/跳阶段/Worker 绕过 ⇒ 拒绝。
8. **非功能**：不可绕过、可恢复、预算受控、证据可复跑。
9. **已确认决策**：复用 decision/session；仅 ZCode 实测；A/B 小样本观察；G0 入口强制。
10. **假设**：A1–A5（见 assumptions.md）。
11. **验收**：RA01–RA15 + 12 场景 + A/B + A01–A12 回归逐项 PASS/FAIL/NE。
12. **非阻塞**：10 个宿主 NOT_EVALUATED。
13. **影响**：flow_gate、verify、decision、context、宿主适配、runtime-skills。
