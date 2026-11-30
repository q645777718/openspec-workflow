# Architecture Fitness: expert-context-governance

## 1. 约束

- 上下文隔离必须在控制器/worker 强制执行，不得只靠提示词。
- 跨专家不得传 session messages；评审 FRESH 不得见 handoff。
- workpad 仍是唯一业务状态源；session 仅为执行元数据。

## 2. 高优 QAS fitness

| QAS | 场景 | 适应度函数（可复跑） | 目标 | 证据 |
|---|---|---|---|---|
| 泄漏防护 | 评审 FRESH | 私有标记不出现在评审 prompt；session 不被传递 | 0 泄漏 | `test_fresh_context...` + 真实 E2E checks |
| 交接完整性 | 下游实现 | decisions/basis/constraints/acceptance 全部到达 | 100% 必填字段 | `test_artifact_only...` + E2E |
| 恢复正确性 | 同专家重试 | 5 项匹配才恢复；错配拒绝且不调用 worker | 0 错配恢复 | `test_session_resume...` + E2E |
| 越权防护 | 角色选择来源 | 未授权/污染来源被拒 | 0 越权 | `test_selective...`/`test_contamination...` |
| 预算治理 | 超预算 | 丢弃可选层但保留 handoff；不足则拒绝 | 不丢决策 | `test_budget...` |

## 3. Seam 影响面

| Seam | 变化 | 影响 |
|---|---|---|
| Controller → Worker | 新增可选 context 字段 | 旧请求兼容；策略由控制器决定 |
| Task Graph → Governor | handoff.context | 旧 change 无该字段不受影响 |
| Session Store → Controller | 私有目录 | 不进入 workpad/证据 |

## 4. ADR 一致性

- 与 ADR-0001（单一权威状态）一致：session/provenance 是执行元数据。
- 与 ADR-0002（blocked 一等）一致：缺失/污染/越权失败关闭。
- 无新增 ADR；跨机器 session 与人类评审替代明确范围外。
