# Assumptions: intent-adaptive-intake

> 与 `clarify.md` §4 对齐；独立文件供 `verify.py assumptions` 扫描。

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | Python 3 标准库足够实现 intake/trace（正则 + markdown 表解析） | 既有 verify.py 无第三方依赖 | 违反硬约束或功能残缺 | `python3 -m py_compile scripts/verify.py` + `selftest` | engineering-backend-architect | validated | 2026-12-01 |
| A2 | clarify「需求画像」与「需求条目」可用固定节标题与表列解析 | 模板 `templates/clarify.md` | intake 漏检或误报 | selftest 好/坏夹具 | engineering-backend-architect | validated | 2026-12-01 |
| A3 | 默认 advisory 不破坏既有活动 change 的 `all` 退出码（仅 ADVISORY 行） | 用户硬约束 | 全仓假红 | `intake` 非 strict 夹具 | engineering-backend-architect | validated | 2026-12-01 |
| A4 | 产物冻结后用 scripts/verify.aggregate 写入真实 baseline-hash；未通过不得写 pass | 台账纪律 + 主 Agent 驳回假 pass | 假 pass 使 G0–G5 不成立 | 冻结→复算→workpad PASS；revision 须真实 PASS 或 blocked | 主 Agent | validated | 2026-11-22 |
