# 审查返工记录（review-remediation）

**Change**: `trusted-evidence-and-reuse-precision`
**来源**: `review-report.md`（Phase 4 首轮 `return-to-phase-3`，微调回流）
**范围**: 只修复阻断项；不扩大范围。

> 本文件是当时返工的**历史快照**（533/1/5）。最新全量结果为 543 / 0 failures / 6 skip（见 `test-results.md` 与 `full-regression.txt`）。

## 阻断项与修复

| # | 阻断项 | 修复 | 新增/更新测试 |
|---|--------|------|---------------|
| 1 | `capabilities._verify_entry` 对非对象 `signature` 抛 `AttributeError`，既不启用也不报告 | 增加 `isinstance(signature, dict)` 类型守卫，返回问题串；`legacy_ctl verify` 输出 JSON 而非 traceback | `LegacyRegistryTests.test_non_object_signature_never_raises_and_enforces`（`"bad"` / `None` / `0`） |
| 2 | `code_assets` 存储记录的非对象 `signature` 抛异常，而非 `ok=False` | `_compare_stored_search` 对 `signature` 做类型守卫；`_load_evidence_key` 读取失败按“密钥不可用”处理 | `TrustedSearchEvidenceTests.test_non_object_store_signature_is_rejected_without_raising` |
| 3 | 只读目标导致 `_load_evidence_key` 抛 `OSError`，`record_search` 直接失败而非 fail closed；误导性 pragma | `record_search` 捕获 `OSError` 并写入 `store_error`，验证阶段拒绝；移除误导注释 | `TrustedSearchEvidenceTests.test_read_only_key_creation_fails_closed` |
| 4 | `is_current_profile` 语义收紧缺测试（advisory） | 增加登记范围语义测试 | `LegacyRegistryTests.test_decision_gate_semantics_follow_registered_scope` |
| 5 | 控制器入口无反向样本（advisory） | 在真实 `run_phase3` 控制器入口加入伪造 NEW 样本，断言在提交前被拒且目标树未改 | `tests.test_workflow_runtime.ControllerTests.test_forged_reuse_analysis_rejects_before_commit` |
| 6 | 证据计数陈旧（QC advisory） | 更新为实际 533/527/1/5 与 111 定向；分模块 63/7/35/6 | `evidence/test-results.md` |
| 7 | 不可读的 legacy 登记密钥抛 `PermissionError`（二次审查阻断） | `_legacy_authorization` / `verify_registry` / `register_legacy` 捕获 `(OSError, ValueError)`；密钥不可用 ⇒ 强制能力全启用、CLI 输出 JSON | `LegacyRegistryTests.test_unreadable_registry_key_enforces_and_cli_stays_json` / `...test_unreadable_env_key_file_enforces` / `...test_register_with_unreadable_key_returns_value_error` |

## 复核命令与结果

| 命令 | 结果 |
|------|------|
| `python3 -m unittest tests.test_trusted_evidence_and_legacy` | Ran 63 / OK / exit 0 |
| `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets tests.test_final_hardening tests.test_codebase_aware_gate` | Ran 110 / OK / exit 0 |
| `python3 -m unittest tests.test_workflow_runtime.ControllerTests.test_forged_reuse_analysis_rejects_before_commit` | Ran 1 / OK / exit 0 |
| `python3 -m unittest discover -s tests -p 'test_*.py'` | Ran 533 / 通过 527 / 失败 1（既存环境项）/ 跳过 5 / exit 1 |

## 未修复（advisory，已登记）

| 项 | 处置 |
|---|---|
| HMAC/canon/key 辅助函数在 `code_assets` 与 `capabilities` 重复 | 保留：两模块信任域不同，合并会扩大耦合；触发条件 = 出现第三个使用方时抽取公共模块 |
| `_text_evidence` / `_compare_stored_search` 较长 | 保留：规则密集且每行有独立断言；抽取会降低可读性 |
| `_reuse_evidence` 仅作兼容视图 | 保留：内部/外部可能引用；删除属破坏性变更 |
| 证据存储只追加增长 | 保留：单项目搜索次数有限；触发条件 = 存储超过 10 MiB 时增加轮转 |
| `requirements.is_opted_in` 仍读显式 `requirement_hardening: true`（仅影响 requirement-ledger 校验是否运行，不影响能力门禁） | 保留：能力门禁已由 `capabilities` 强制；迁移 opt-in 语义会使三个既存活动 change 需要补基线，属独立 change。触发条件 = 下一次 requirement 门禁语义变更 |
