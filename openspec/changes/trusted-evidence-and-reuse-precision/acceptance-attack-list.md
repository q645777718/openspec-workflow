# Acceptance Attack List: trusted-evidence-and-reuse-precision

**产出者**: `testing-acceptance-adversary`（与样本作者 Maker≠Checker）

| 攻击 ID | 描述 | 严重度 | 依据（清单行/活库 INV-/P-） | 关闭动作 |
|---|---|---|---|---|
| ATK-1 | 手工构造两条全字段 `trust=tool`/`source=code_assets.record_search` 的查询记录 | high | INV-SEARCH-1；`TrustedSearchEvidenceTests.test_full_forged_trust_tool_is_rejected` | 关闭：按 query_id 回读 trusted store 失败即拒绝 |
| ATK-2 | 篡改存储中的结果或哈希后保留旧签名 | high | INV-SEARCH-2；`TrustedSearchEvidenceTests.test_result_hash_recomputes` | 关闭：签名与结果哈希复算均校验 |
| ATK-3 | 借用其他项目/change/task 的真实记录 | high | INV-SEARCH-3；`TrustedSearchEvidenceTests` 跨作用域样本 | 关闭：项目路径、fingerprint、change/task 绑定 |
| ATK-4 | 复制合法 legacy 登记到另一 change/工作区 | high | INV-LEGACY-1；`LegacyRegistryTests.test_copied_legacy_fields_for_other_change_rejected` | 关闭：change 名 + repo_root 绑定 + HMAC |
| ATK-5 | 篡改登记签名/批准人/理由或使用过期条目 | high | INV-LEGACY-2；`test_forged_signature_rejected` / `test_forged_approver_or_reason_rejected` / `test_expired_registry_entry_rejected` | 关闭：签名与有效期校验 |
| ATK-6 | 删除 `.openspec.yaml` 或能力字段以关闭门禁 | high | INV-CAP-1；`LegacyRegistryTests.test_self_declared_*_rejected` | 关闭：缺失/普通配置一律按强制能力 |
| ATK-7 | 用同名方法声明冒充复用 | high | INV-REUSE-1；`ReferenceEvidenceTests.test_java_method_declaration_rejected` | 关闭：声明识别优先，声明存在即拒绝 |
| ATK-8 | 用注释/字符串/未使用导入/测试名冒充复用 | high | INV-REUSE-2；`test_comment_rejected` / `test_string_rejected` / `test_unused_import_rejected` | 关闭：去噪 + 强引用分类 |
| ATK-9 | 用无法解析的语言/歧义语法逼出假阳性 | high | INV-REUSE-3；`ReferenceEvidenceTests` 歧义样本 | 关闭：保守拒绝并要求人工复核 |
| ATK-10 | 同机同权限读取密钥并自行签名 | low | INV-KEY-1；`security-analysis.md` 残余风险 | 推迟：无法密码学排除；触发条件 = 出现跨机/多租户审批需求时重评 |
| ATK-11 | 通过 capability/空决策类型/零决策入口绕过 L2/L3 门禁 | high | INV-DECISION-1；`test_flow_gate_unconfigured_is_needs_decision_not_silent` / `test_flow_gate_pending_is_needs_decision_with_present_command` | 关闭：NEEDS_DECISION + 非零退出 + 弹窗载荷 |
| ATK-12 | 用 agent-mediated 或伪造 challenge 批准 L3 | high | INV-DECISION-2；`test_l3_agent_mediated_trust_denied` / `test_wrong_challenge_rejected` | 关闭：trust/challenge/nonce 绑定 |
