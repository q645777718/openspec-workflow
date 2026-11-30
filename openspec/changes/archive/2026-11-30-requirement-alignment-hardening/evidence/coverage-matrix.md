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
| REQ-RA-8 | 独立对抗 | 负：finding 未落 store / 改 finding | test_findings_are_covered_by_baseline_hash,test_evidence_copy_contains_findings_and_signature | L2 | `unittest` → OK；E2E findings 4/4 入 store（含 blocking 阴性） | wired |
| REQ-RA-9 | 宿主交互 | 负：非 ZCode | dec-fb41 (host-native zcode) | L3 | decision store → APPROVED | wired |
| REQ-RA-10 | 共同理解 | 负：哈希漂移 | test_tamper_breaks_baseline | L2 | `unittest` → OK | wired |
| REQ-RA-11 | G0 | 负：缺基线/伪造 | test_requirement_gate | L2 | `unittest` → OK | wired |
| REQ-RA-12 | 变更失效 | 负：编辑后自动失效 | test_auto_invalidate_on_edit | L1 | `unittest` → OK | wired |
| REQ-RA-13 | 上下文继承 | 负：私有会话 | test_project_knowledge_context | L2 | `unittest` → OK | wired |
| REQ-RA-14 | 绕过防护 | 负：伪造 decision/重算明文哈希/无密钥 | test_tamper_with_recomputed_plain_hash_is_caught,test_missing_key_blocks_gate,test_signed_baseline_passes_gate | L2 | `unittest` → OK；E2E tamper caught | wired |
| REQ-RA-15 | 需求→代码闭环 | 负：未跑新链 | test_ra_full_chain | L3 | `python3 scripts/e2e/ra_full_chain.py` → PASS；red=3 failures→green=OK | wired（确认环节 harness terminal，宿主弹窗归 RA09） |
