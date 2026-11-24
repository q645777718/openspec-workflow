# Assumptions: verify-summary-not-evaluated

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | JSON 与文本可共用同一退出码函数 | 两个出口同源 Report | 两出口分叉，自动化误判 | `python3 scripts/verify.py selftest` 的 JSON 对齐断言 | verify-maintainer | validated | 2026-11-24 |
| A2 | 仓库内没有把 `verify.py all` 退出 0 当唯一绿灯的 CI | `rg "verify.py all" .github scripts` 无工作流命中 | 升级后 CI 误判 | 检索命令输出落 `evidence/gates/` | verify-maintainer | validated | 2026-11-24 |
| A3 | 空闲态业务检查可安全收敛为 SKIP | 这些检查的对象就是活动 change | 接线漂移延迟暴露 | 登记为已知风险；活动态 `all` 仍覆盖 | architect | open | 2026-12-31 |
