# Architecture: requirement-alignment-hardening

- 需求侧：InterviewStore、QuestionLedger、AssumptionLedger、RequirementBaseline、AdversarialReview、ChangeImpact。
- 门禁：G0 DoR + DecisionGate（L2/L3、hash-bound）。
- 上下文：需求基线作为 change 级知识，按角色注入；私有会话隔离。
- 宿主：adapters/probe；ZCode 实测，其余 NE。
