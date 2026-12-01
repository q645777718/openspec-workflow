# Acceptance Samples: trusted-evidence-and-reuse-precision

**产出者**: Phase 1（`testing-acceptance-author`）  **消费方**: Phase 3 实现专家
**对抗视角**: 伪造、篡改、跨项目/change 借用、旧指纹、重复策略、声明冒充、授权复制。

| 判据 | 层（L1/L2/L3） | VERIFY（可执行命令） | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） |
|------|----------------|----------------------|--------------------------|------------------------------|
| AS-T1-1 | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests.test_full_forged_trust_tool_is_rejected` | 真实两策略记录 → NEW 通过 | 全字段伪造 `trust=tool` → 拒绝 |
| AS-T1-2 | L1 | `...test_full_fields_source_string_without_store_is_rejected` | 真实记录在存储中 | 仅 `source` 字符串、未写入存储 → 拒绝 |
| AS-T1-3 | L1 | `...test_random_query_id_is_rejected` | 存在 query_id → 可回读 | 随机 query_id → 拒绝 |
| AS-T1-4 | L1 | `...test_modified_result_sha_is_rejected` / `...test_modified_result_with_old_hash_is_rejected` | 哈希可复算 | 改结果或哈希 → 拒绝 |
| AS-T1-5 | L1 | `...test_project_a_record_for_project_b_is_rejected` / `...test_other_change_binding_is_rejected` | 同项目同 change | 跨项目/change/task → 拒绝 |
| AS-T1-6 | L1 | `...test_stale_fingerprint_is_rejected` | 源码未变 | 源码变化后旧记录 → 拒绝 |
| AS-T1-7 | L1 | `...test_duplicate_same_query_is_rejected` | 两种不同策略 | 同一策略/内容两次 → 拒绝 |
| AS-T1-8 | L1 | `...test_missing_store_is_rejected` / `...test_corrupt_store_is_rejected` / `...test_deleted_real_record_is_rejected` | 存储完好 | 缺失/损坏/删除 → 拒绝 |
| AS-T1-9 | L1 | `...test_real_two_strategies_pass` / `...test_real_zero_candidates_pass` / `...test_analyze_real_entry_binds_store` | 零候选但真实执行 → 通过 | — |
| AS-T2-1 | L2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests.test_self_declared_adr_source_rejected` 等三项 | 合法登记 → 仅范围关闭 | 自声明 + 归档/ADR/证据 → 四项仍启用 |
| AS-T2-2 | L1 | `...test_copied_legacy_fields_for_other_change_rejected` / `...test_registry_registered_change_id_mismatch_rejected` | change 精确匹配 | 复制到其他 change → 拒绝 |
| AS-T2-3 | L1 | `...test_forged_signature_rejected` / `...test_forged_approver_or_reason_rejected` / `...test_expired_registry_entry_rejected` | 签名/理由/批准人有效 | 伪造或过期 → 拒绝 |
| AS-T2-4 | L1 | `...test_registry_missing_corrupt_malformed_rejected` / `...test_registry_without_key_rejected` | 登记可验证 | 缺失/损坏/无密钥 → 全启用 |
| AS-T2-5 | L2 | `...test_registered_legacy_narrow_scope_only` / `...test_registered_legacy_out_of_scope_stays_enabled` | 登记子集关闭 | 范围外能力仍启用 |
| AS-T2-6 | L1 | `...test_normal_current_change_unaffected` | 普通 change 不受影响 | — |
| AS-T3-1 | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests.test_java_method_declaration_rejected` 等三项 | 真实调用 → 通过 | Java/Python/JS 同名声明 → 拒绝 |
| AS-T3-2 | L1 | `...test_local_variable_rejected` / `...test_unused_import_rejected` / `...test_comment_rejected` / `...test_string_rejected` / `...test_test_name_and_message_rejected` | 真实引用 | 局部变量/导入/注释/字符串/测试名 → 拒绝 |
| AS-T3-3 | L1 | `...test_declaration_plus_local_call_rejected` / `...test_only_type_definition_rejected` | 真实引用 | 声明+本地调用、仅类型定义 → 拒绝 |
| AS-T3-4 | L1 | `...test_real_constructor` / `...test_dependency_injection_and_use` / `...test_inheritance` / `...test_composition_and_delegation` / `...test_static_call` / `...test_annotation_multiline_generic_use` | 构造/注入/继承/组合/静态 → 通过并给出 kind | — |
| AS-T4-1 | L2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests.test_verify_reuse_first_rejects_forged_new` / `...test_flow_gate_codebase_aware_rejects_forged_new` | 真实入口接受真实记录 | 伪造 NEW 在入口被拒 |
| AS-T4-2 | L2 | `...test_requirement_gate_rejects_self_declared_legacy` / `...test_requirement_gate_honors_registered_legacy` | 登记授权在入口生效 | 自声明在入口被拒 |

样本类型：positive 与 negative 成对覆盖。

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-T1 | AS-T1-1..9 | 查询证据 |
| REQ-T2 | AS-T2-1..6 | 历史兼容授权 |
| REQ-T3 | AS-T3-1..4 | 引用证据 |
| REQ-T4 | AS-T4-1..2 | 入口一致 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| query_id not found | AS-T1-1/2/3 | 拒绝 |
| signature mismatch | AS-T1-4/T2-3 | 拒绝 |
| fingerprint is stale | AS-T1-6 | 拒绝 |
| store missing/corrupt | AS-T1-8 | 拒绝 |
| legacy registry missing/unverifiable | AS-T2-4 | 强制能力启用 |
| declaration is not reuse | AS-T3-1/3 | 拒绝 |

## seam × 边界类勾选

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S1 查询证据 | AS-T1-8 | AS-T1-1 | AS-T1-7 | AS-T1-4 | AS-T1-7 | AS-T1-8 | N/A: 追加使用文件锁，非分布式验收 | N/A: 证据不含会话 | AS-T4-1 | N/A: 无容量 N |
| S2 能力授权 | AS-T2-4 | AS-T2-1 | AS-T2-5 | AS-T2-3 | AS-T2-2 | AS-T2-4 | N/A: 单进程解析 | N/A: 策略无会话 | AS-T4-2 | N/A: 无容量 N |
| S3 引用证据 | AS-T3-2 | AS-T3-1 | AS-T3-3 | AS-T3-1 | AS-T3-2 | AS-T3-2 | N/A: 纯函数 | N/A: 纯函数 | AS-T3-4 | N/A: 无容量 N |

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 不可伪造 | L1 | `...TrustedSearchEvidenceTests` | 真实记录通过 | 伪造/篡改/跨域拒绝 |
| QAS-2 授权可审计 | L2 | `...LegacyRegistryTests` | 登记范围生效 | 自声明/伪造/复制拒绝 |
| QAS-3 语义精确 | L1 | `...ReferenceEvidenceTests` | 真实引用通过 | 声明/弱引用拒绝 |
| QAS-4 入口一致 | L2 | `...EntryPointTests` | 入口接受真实记录 | 入口拒绝伪造/自声明 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 真实 `record_search` → `verify_applied(NEW)` 通过；全字段伪造拒绝 |
| VERIFY | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` |
| 完成层 | L2 |
| 禁止 | 只测底层函数、不证明入口、用 Mock 代替真实记录 |

## 闭环门闩（跨 seam / 跨进程 change 必填）

| 字段 | 值 |
|------|-----|
| 门闩 | 分析执行层 → 证据存储 → 候选应用/codebase-aware/reuse-first |
| VERIFY | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` |
| 禁止 | 只证明底层函数、不证明主入口 |

### 闭环 hop 证据（强制）

| hop-id | 声明边（from → to） | 来源（IX/AS） | 结构证据 | 结论 | 处置 |
|--------|---------------------|---------------|----------|------|------|
| H1 | 复用分析 → 证据存储 | IX1 / AS-T1-9 | `record_search` 写入存储（调用点核对） | WIRED | — |
| H2 | 证据存储 → 候选应用/门禁 | IX2 / AS-T4-1 | `verify_search_evidence` 在 flow_gate/verify/workflow_ctl 调用 | WIRED | — |
| H3 | 签名登记 → 能力策略 → 门禁 | IX3/IX4 / AS-T4-2 | `capabilities.resolve` 被 flow_gate 三处调用 | WIRED | — |
| H4 | 候选文本 → 引用证据 → 候选应用 | IX5 / AS-T3-4 | `_reference_evidence` 经 `verify_applied` 调用 | WIRED | — |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红（缺陷复现） | 手工两条全字段 `trust=tool` 的 NEW 记录 | 修复前通过（归档报告 §2-F2） | AS-T1-1 |
| 回滚（修复后） | 同一构造 | 拒绝：not found in trusted evidence store | AS-T1-1 |
| 种红（缺陷复现） | 自声明 legacy + ADR + 任意理由 | 修复前四项全关（归档报告 §2-F4） | AS-T2-1 |
| 回滚（修复后） | 同一配置 | 四项全部启用 | AS-T2-1 |
| 种红（缺陷复现） | `void CurrencyFormatter(String x) { return; }` | 修复前 `method_call` 通过（归档报告 §2-F3） | AS-T3-1 |
| 回滚（修复后） | 同一文本 | 拒绝：declaration is not reuse | AS-T3-1 |

## 样本缺口

- 无矩阵级缺口。不支持语言的复杂语法按“保守拒绝/人工复核”处置；这是有意的安全边界，不是未测缺口。
