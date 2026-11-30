# Tasks: codebase-aware-workflow-orchestration

| ID | 任务 | 依赖 | 状态 |
|---|---|---|---|
| T00 | W0 走通骨架（profile→Phase1 门禁→真实单任务 E2E） | — | done |
| T01 | 审计现有 CodeGraph/工作流集成并建差距矩阵 | — | done |
| T02 | CodeGraph 生命周期（probe/consent/init/sync/fingerprint/degrade） | T00 | W0 走通骨架（profile→Phase1 门禁→真实单任务 E2E） | — | done |
| T01 | done |
| T03 | 项目探索与画像 | T00 | W0 走通骨架（profile→Phase1 门禁→真实单任务 E2E） | — | done |
| T01 | done |
| T04 | 架构/规范画像 | T03 | done |
| T05 | 代码资产注册与复用分析 | T03 | done |
| T06 | 项目知识注入专家上下文 | T03,T04,T05 | done |
| T07 | 四个 verify 检查 + flow_gate 强制门禁 | T02,T04,T05 | done |
| T08 | 真实 Java 单任务 E2E | T02,T06 | done |
| T09 | 完整六阶段链路 E2E | T07,T08 | pending |
| T10 | 真正独立上下文验收（CB15） | T09 | pending |
