# Spec: codebase-aware-workflow-orchestration

## Requirement

### R1 项目自动探索

正常工作流入口能够发现目标项目的语言、构建、模块、入口、测试与规范来源，并形成带证据的项目画像。

### R2 CodeGraph 自动生命周期

在获得目标仓一次性授权后，入口自动探测、初始化/复用、增量同步索引；不可用时显式降级或阻塞。

### R3 架构识别

基于源码内容标记识别项目级与模块级架构，允许混合与未知，并提供证据与置信度。

### R4 工程规范识别

区分显式规范来源与从代码观察到的惯例，不把观察直接提升为强制规范。

### R5 代码资产发现

发现真实可复用组件，记录文件/行号/符号与限制；不以类名单独判定语义。

### R6 复用优先决策

按 REUSE→EXTEND→REFACTOR→NEW 形成判断；NEW 必须提供实际检索记录与必要性理由。

### R7 六阶段接入

项目知识与 CodeGraph 在阶段入口与专家上下文中生效，而非仅存在于独立脚本。

### R8 专家按需上下文

不同角色按权限获得项目知识；独立评审不继承实现者私有会话。

### R9 程序化门禁

缺失、失效、伪造或不满足要求的项目认知与复用证据必须被拒绝。

### R10 索引新鲜度

代码变化、分支/工作区变化能够使索引失效并触发同步或显式过时状态。

### R11 故障恢复及降级

工具缺失、版本不符、init 失败、索引过期均给出 DEGRADED/BLOCKED 与原因，不冒充 OK。

### R12 成本及性能治理

复用生命周期状态与指纹，避免重复全量扫描；记录查询与阶段耗时预算。

### R13 重大人工决策

核心架构、重大复用与新增决策接入统一人工决策体系，未获批不得推进。

### R14 真实业务 E2E

在存量业务项目中用真实模型与隔离执行完成开发、测试与证据落盘。

### R15 独立验收及回归

全部受影响测试与冻结契约回归通过，并由独立上下文验收给出逐项结论。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|---|---|---|---|---|---|
| V1-R1-1 | 项目画像内容 | 在 Java 样例运行画像并抽查字段 | 语言/构建/模块/入口有真实证据 | Phase 1 / architect | fatal |
| V1-R1-2 | 画像新鲜度 | 修改文件后重算指纹 | 状态变为 STALE | Phase 1 / architect | fatal |
| V1-R2-1 | 生命周期正常路径 | consent 后 ensure | 返回 OK 或 STALE，不伪造 | Phase 1 / architect | fatal |
| V1-R2-2 | 生命周期异常路径 | 缺工具/版本不符/无 consent | DEGRADED/BLOCKED | Phase 1 / architect | fatal |
| V1-R3-1 | MVC/DDD/混合识别 | 三个样例工程 | 风格正确且有源码样本 | Phase 1 / architect | fatal |
| V1-R3-2 | 误导目录 | domain 目录放普通类 | 返回 unknown 或低置信 | Phase 1 / architect | fatal |
| V1-R4-1 | 规范观察 | 样例含统一返回/异常/事务 | 观察项有文件样本 | Phase 1 / architect | fatal |
| V1-R5-1 | 资产发现 | 样例含幂等/锁/结果组件 | 资产含文件/行号/符号 | Phase 1 / architect | fatal |
| V1-R6-1 | 复用判断 | 有候选/无候选/废弃候选 | REUSE/NEW/REFACTOR 正确 | Phase 1 / architect | fatal |
| V1-R6-2 | NEW 门槛 | 空需求或无检索 | BLOCKED 或拒绝 | Phase 1 / architect | fatal |
| V1-R7-1 | 阶段读取 | phase 1 读取画像/复用 | 缺失/过期即失败 | Phase 1 / orchestrator | fatal |
| V1-R8-1 | 上下文注入 | 组装专家上下文 | 含项目知识且无 session | Phase 3 / backend | fatal |
| V1-R9-1 | 门禁拒绝 | 删除画像/伪造复用 | 入口 FAIL | Phase 1 / orchestrator | fatal |
| V1-R10-1 | 索引新鲜度 | 改文件后检查 | 过期被检出 | Phase 3 / backend | fatal |
| V1-R11-1 | 降级原因 | 模拟失败 | 有可读原因 | Phase 1 / backend | fatal |
| V1-R12-1 | 幂等/预算 | 连续两次 ensure | 不重复 init | Phase 1 / backend | fatal |
| V1-R13-1 | 决策门禁 | pending 决策 | 不推进 | Phase 0–5 / orchestrator | fatal |
| V1-R14-1 | 真实 E2E | Java 单任务真实模型 | 候选+测试证据 | Phase 3 / testing-integration | fatal |
| V1-R15-1 | 回归/独立验收 | 全量测试 + 独立评审 | 全过且无伪造 | Phase 4/5 / reviewer | fatal |

## Definition of Done

- [x] 需求基线已由真实用户确认，且来源可追溯。
- [x] 项目画像/架构画像/资产地图可复跑，缺失或过期会被拒绝。
- [x] 复用分析含真实检索与候选证据；NEW 有理由。
- [x] Phase 1 入口读取项目知识；无效即失败。
- [x] 上下文注入项目知识且独立评审隔离不被破坏。
- [x] 真实模型 E2E 有候选与测试证据（单任务切片）。
- [x] 全量受影响测试通过；已知缺口逐项登记。
- [x] 运行时副本已同步，且其派生标记的 revision 已更新。
- [ ] CB15 真正独立上下文验收（当前同机会话，degraded）。
