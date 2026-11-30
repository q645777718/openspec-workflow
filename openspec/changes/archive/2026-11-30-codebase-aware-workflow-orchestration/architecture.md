# Architecture: codebase-aware-workflow-orchestration

- 控制面：flow_gate（入口/门禁）、wf/{codegraph_lifecycle,project_discovery,architecture_profiler,code_assets}、context_governance、decision。
- 数据：target `.openspec/*.json`（project/architecture/assets）、`.codegraph/lifecycle.json`、change `evidence/reuse-analysis.json`。
- Seam：SDD 入口 → flow_gate → 项目知识/CodeGraph → 专家上下文 → 候选/测试 → 评审。
- 失败模式：缺画像/伪造复用/索引过期 ⇒ 拒绝；工具不可用 ⇒ DEGRADED/BLOCKED。
