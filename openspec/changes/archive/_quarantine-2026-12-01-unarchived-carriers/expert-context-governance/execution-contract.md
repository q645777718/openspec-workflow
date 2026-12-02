# Execution Contract: expert-context-governance

**Change**: `expert-context-governance`
**Status**: designed
**输入**: proposal/design/spec/acceptance-samples

## 票

| Title | What it delivers | 执行者 | Blocked by | Status | attempt | implementation notes | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| W0 走通骨架 | 真实 Docker worker + 真实模型上下文治理走通骨架 | testing-integration | — | done | 1 | 单元→集成→E2E | context_governance_e2e PASS |
| T01 上下文治理核心 | 四策略、handoff 完整性、权限/污染/预算/provenance、Session 存储 | engineering-software-architect | — | done | 1 | 新模块复用 context.py；JSON 策略 | 治理单元/集成测试通过 |
| T02 worker 协议与恢复 | context 字段、SESSION_RESUME restore、snapshot 捕获、其余策略拒绝 messages | engineering-backend-architect | T01 | done | 1 | 协议可选字段；worker 双重校验 | Node 测试 24 通过 |
| T03 控制器集成与真实 E2E | 控制器策略选择、session 保存、跨专家/Fresh/Resume 真实多 Agent 验证、文档五项闭环 | testing-integration | T01,T02 | done | 1 | docker worker + 真实模型 | context_governance_e2e PASS |

## W0 走通骨架

- **DoD 层**: L3
- 骨架路径：治理单元测试 → 控制器集成（ARTIFACT_ONLY/FRESH/SESSION_RESUME）→ 真实 Docker worker + 真实模型多 Agent E2E（context_governance_e2e PASS）。
- 证据：`evidence/context-e2e-summary.json`。
