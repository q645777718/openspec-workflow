# 独立验收发现 → 修复记录

独立验收（`independent-acceptance-report.md`）结论为 FAIL，发现 2 个可修复缺陷与 3 个 NE/剩余风险。本文件记录修复后状态：

| 发现 | 处置 | 证据 |
|------|------|------|
| `agent-mediated` 可批准 L2 | 已从 `templates/decision-matrix.json` 的 `L2_allowed` 移除；新增测试 | `python3 -m unittest tests.test_unified_decision tests.test_decision_wiring` OK |
| `def 同名(` 被误判为复用 | `_reuse_evidence` 先剥离 `def/function NAME(`；新增反例测试 | `tests.test_final_hardening.ReuseVerificationTests.test_def_named_like_candidate_is_not_reuse` |
| NEW 查询证据可同权限伪造 `trust="tool"` | **剩余风险**：同机同权限无法密码学排除；已登记，建议后续引入宿主签名 | — |
| FH09/FH10/FH11 缺真实用户/CodeGraph/多宿主 | NOT_EVALUATED | `acceptance-matrix.md` |
| A01—A12 原文缺失 | NOT_EVALUATED（不臆造） | `acceptance-matrix.md` |
| regression-results.json 陈旧计数 | 已重跑覆盖 | `evidence/regression-results.json` |
