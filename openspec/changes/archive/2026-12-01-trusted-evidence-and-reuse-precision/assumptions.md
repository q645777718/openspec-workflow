# Assumptions: trusted-evidence-and-reuse-precision

| id | 假设 | 依据 | 影响 | 验证 | Owner | 状态 | 到期 |
|----|------|------|------|------|-------|------|------|
| A1 | 当前仓库不存在需要兼容的真实 legacy change | 全仓检索 `capability_profile: legacy` 仅出现在测试夹具与归档报告 | 空登记即可；无需迁移真实 change | `rg "capability_profile: legacy" openspec/`（夹具/归档外为空） | product-manager | validated | 2026-11-30 |
| A2 | HMAC 密钥可由环境变量或项目受控文件提供；同机同权限读取属已登记剩余风险 | 现有 requirements/decision 模块同构做法 | 不宣称密码学隔离；环境变量优先 | `evidence/security-analysis.md` | engineering-software-architect | validated | 长期 |
| A3 | 单进程 CLI 足以覆盖证据写入；文件锁仅防同机并发写坏 | 流水线运行模型为单控制器进程 | 不设分布式一致性门禁 | `evidence/test-results.md` 回归 | engineering-backend-architect | validated | 长期 |
| A4 | 旧 NEW 分析无可信记录时被拒是可接受迁移代价 | 旧分析本可由重新执行搜索恢复 | 升级后需重跑搜索 | `test_analyze_real_entry_binds_store` | project-manager-senior | validated | 2026-12-31 |
