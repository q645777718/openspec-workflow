# Coverage Matrix: requirement-alignment-hardening

**Change**: `requirement-alignment-hardening`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---|---|---|---|---|---|---|
| REQ-RA-1 | 入口访谈 | 负：未确认进设计 | test_requirement_gate_entry | L2 | `unittest` → OK | wired |
| REQ-RA-2 | 项目知识 | 负：缺 context 拒绝 | test_requirement_gate_context | L1 | `unittest` → OK | wired |
| REQ-RA-3 | 意图分离 | 负：solution 无 goal | test_goal_required | L1 | `unittest` → OK | wired |
| REQ-RA-4 | 隐含/联动 | 负：阻塞 finding | test_sc05_cross | L1 | `unittest` → OK | wired |
| REQ-RA-5 | 分类/预算 | 负：A 无证据/B 未答 | test_a_class_requires_evidence,test_question_budget | L1 | `unittest` → OK | wired |
| REQ-RA-6 | 恢复 | 负：暂停/恢复 | test_pause_resume | L1 | `unittest` → OK | wired |
| REQ-RA-7 | 来源台账 | 负：推断无证据 | test_sc02 | L1 | `unittest` → OK | wired |
| REQ-RA-8 | 独立对抗 | 负：阻塞 finding 未关 | test_sc05_adversarial | L2 | 独立评审报告 → 已处理；owner=testing-acceptance-adversary；处置=修补主要项，剩余 findings 落 store | gap | gap |
| REQ-RA-9 | 宿主交互 | 负：非 ZCode | dec-fb41 (host-native zcode) | L3 | decision store → APPROVED | wired |
| REQ-RA-10 | 共同理解 | 负：哈希漂移 | test_tamper_breaks_baseline | L2 | `unittest` → OK | wired |
| REQ-RA-11 | G0 | 负：缺基线/伪造 | test_requirement_gate | L2 | `unittest` → OK | wired |
| REQ-RA-12 | 变更失效 | 负：编辑后自动失效 | test_auto_invalidate_on_edit | L1 | `unittest` → OK | wired |
| REQ-RA-13 | 上下文继承 | 负：私有会话 | test_project_knowledge_context | L2 | `unittest` → OK | wired |
| REQ-RA-14 | 绕过防护 | 负：伪造 decision type/hash | test_sc09_gate | L2 | 无密钥签名 ⇒ PARTIAL；owner=engineering-software-architect；处置=外部密钥签名路线 | gap |
| REQ-RA-15 | 需求→代码闭环 | 负：无新链 | test_sc12_e2e_evidence | L3 | 未新链 ⇒ PARTIAL；owner=testing-integration；处置=新链排期 | gap |
