# Design: codebase-aware-workflow-orchestration

## 0′. 扫读摘要

先建立项目画像与 CodeGraph 生命周期，再让需求/设计/实现/评审共享按权限分层的项目知识；
复用优先由资产地图与检索证据驱动；所有判断可由 verify 检查复算。

## 1. Architecture Overview

控制面新增四个模块：`codegraph_lifecycle`（探测/consent/init/sync/指纹/降级）、
`project_discovery`（语言/构建/模块/入口/测试/规范来源）、`architecture_profiler`
（内容标记识别项目/模块风格 + 规范观察 + 依赖违规）、`code_assets`（资产注册 + 复用分析）。
`targetctl profile` 负责项目级产物；`flow_gate` 负责阶段入口读取与拒绝；`context_governance`
把 L1/L2 知识注入专家上下文；`verify.py` 提供四个可复跑检查。

## 候选方案与取舍

| 候选 | 决策因素 | 可逆性 | 否决理由 / 改选触发 |
|---|---|---|---|
| A 增量接线（采用） | 复用 flow_gate/decision/context，不新建平行工作流 | 高（可关 codebase_aware） | 若现有入口无法承载则改选 B |
| B 独立项目认知服务 | 隔离强、可独立部署 | 低（新进程/存储/运维） | 与“不新建平行工作流”冲突 |
| C 只改提示词/SKILL | 成本最低 | 高 | 指令禁止；无法拒绝伪造证据 |

### 候选 A：在现有门禁上增量接线（采用）

- 决策因素：不推倒重来、复用 flow_gate/decision/context、可在同一 change 内回滚。
- 可逆性：高（新增模块与入口，可关闭 `codebase_aware` 开关）。
- 否决理由：无。
- 改选触发：若现有 flow_gate 语义无法承载项目认知（例如需要跨进程服务），再评估独立服务。

### 候选 B：新建独立“项目认知服务”

- 决策因素：隔离性强、可独立部署。
- 可逆性：低（新进程/新存储/新运维面）。
- 否决理由：与“不新增平行工作流”冲突，且当前单机控制面足够。
- 改选触发：多目标仓并发、跨机器共享索引成为硬需求。

### 候选 C：只改提示词/SKILL

- 否决理由：指令明确禁止；无法程序化拒绝伪造证据。

## 机制如何支撑（业务落地支撑）

| 业务结果 | 机制 | 验收映射 |
|---|---|---|
| 设计前理解项目 | 项目画像 + 架构画像 + 资产地图 | V1-R1-1/V1-R3-1/V1-R5-1 |
| 不重复造轮子 | 复用分析 + 候选源码证据 + NEW 门槛 | V1-R6-1/V1-R6-2 |
| 无共识不设计 | G0 + 决策门禁 + 阶段入口拒绝 | V1-R7-1/V1-R9-1 |
| 项目知识到达专家 | context_governance L1/L2 注入 | V1-R8-1 |
| 失败可解释 | lifecycle DEGRADED/BLOCKED + 原因 | V1-R11-1 |

## 质量属性 / QAS

| QAS | 刺激 | 响应 | 度量 | 机制 | fitness check |
|---|---|---|---|---|---|
| 不可绕过 | 伪造画像/缺失复用证据 | 阶段入口拒绝 | 负样本 100% 被拒 | flow_gate `_codebase_aware_gate` + verify 检查 | `python3 scripts/flow_gate.py phase --phase 1`（负样本）+ `verify.py reuse-first` |
| 可追溯 | 需要解释某判断 | 给出命令/退出码/输出哈希 | 每个 action 有证据 | lifecycle/actions + profile evidence | `python3 -m unittest tests.test_codegraph_lifecycle` |
| 性能受控 | 大仓重复扫描 | 复用指纹与 lifecycle state | 第二次不重复 init | fingerprint + state | `unittest tests.test_codegraph_lifecycle` 幂等用例 8/8 |
| 隔离 | 独立评审 | 不继承私有会话 | FRESH 注入 session 必失败 | context_governance | `unittest tests.test_project_knowledge_context` 3/3 |
| 降级诚实 | 工具缺失/版本不符 | DEGRADED/BLOCKED + 原因 | 不返回 OK | lifecycle ensure | `unittest tests.test_codegraph_lifecycle` 缺工具/版本不符用例 |

## 4. Seams

- 入口 seam：`flow_gate start/phase`（唯一阶段入口）。
- 知识 seam：target `.openspec/*.json` → `context_governance`。
- 证据 seam：change `evidence/*.json` → `verify.py`。
- 工具 seam：CodeGraph CLI（钉版本；不可用显式降级）。

## 6. Failure Modes and Blast Radius

| 失败 | 影响 | 处置 |
|---|---|---|
| 画像伪造/过期 | 设计基于错误项目认知 | 阶段入口拒绝，要求重跑 profile |
| 索引未初始化/版本不符 | 结构查询不可用 | DEGRADED/BLOCKED，记录原因 |
| 复用分析伪造 | 重复造轮子 | 要求候选源码证据；NEW 需 ≥2 检索 |
| 架构画像误判 | 错误约束 | 内容标记 + unknown + 证据；不强制套用 |

## 10. Walking Skeleton / Viability Spike (W0)

W0 = `targetctl profile` 在 Java 样例上产出 project/architecture/assets 三个 JSON，
且 `flow_gate phase --phase 1` 能读取并通过；负样本 = 删除画像后同一入口必须失败。

## 加深（DEEPENING）

N/A：复用既有单机控制面，无跨进程/新中间件/难回退变更；若未来引入独立项目认知服务，再开 design-it-twice。

## 11. Evolution / Revisit Triggers

- 需要 worktree 级索引隔离时扩展 lifecycle。
- 需要角色内容级差异化时扩展 context_governance 的检索策略。
- CodeGraph 版本升级时更新 pin 与 consent。
