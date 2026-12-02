# Tasks: expert-context-governance

| ID | 任务 | 执行者 | Blocked by | 状态 | 验收 | 证据 |
|----|------|--------|------------|------|------|------|
| T01 | 上下文治理核心（策略/完整性/权限/污染/预算/provenance/session） | engineering-software-architect | — | done | 治理单元/集成测试通过 | evidence/T01.md |
| T02 | worker 协议与 Session 恢复 | engineering-backend-architect | T01 | done | Node 测试通过 | evidence/T02.md |
| T03 | 控制器集成、真实多 Agent E2E、五项闭环文档 | testing-integration | T01,T02 | done | E2E PASS | evidence/T03.md |
