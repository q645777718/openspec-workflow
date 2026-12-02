# Open Questions: cursor-sdd-e2e-dogfood

| ID | 问题 | 为何阻塞 / 影响 | 状态 |
|----|------|-----------------|------|
| Q1 | e2e「完成」的最小定义是什么？ | 决定阶段深度、实现切片与 G5 是否必须 | **closed** → A（G0→G5 + H1 respond + 最小切片） |
| Q2 | 主线代码 / 最小实现切片策略？ | 决定能否只写 change 产物；暴露洞时是否允许修主线 | **closed** → A（默认不改主线；洞→另开修复 change） |
| Q3 | 不改主线时，G3「实现切片」落什么？ | 决定 Phase 1/3 产物形状与可证伪证据 | **closed** → A（复跑既有脚本；无新可执行代码） |
| Q4 | 强制 H1 `decision_ctl respond` 插在哪？ | 决定何时触发真实人工决策证据 | **closed** → A（Phase 3 前） |
| Q5 | 是否确认共同理解并结束 Phase 0？ | G0 出口 | **closed** → A（结束 Phase 0，进 Phase 1） |
