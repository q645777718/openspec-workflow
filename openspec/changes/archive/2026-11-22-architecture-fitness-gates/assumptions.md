# Assumptions: architecture-fitness-gates

> 与 `clarify.md` §4 对齐；独立文件供 `verify.py assumptions` 扫描。

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 可用反引号命令或已声明工具名表达 fitness/兜底，无需第三方库解析 | 既有 verify.py | 无法机械核命令 | selftest 正负样本 | engineering-software-architect | open | 2026-12-15 |
| A2 | 「高优先级 QAS」可从 design 表列或显式标记解析 | design 模板约定 | 漏检/误检 | selftest 夹具 | engineering-software-architect | open | 2026-12-15 |
| A3 | 未授权不同步运行时副本不影响本 change 规则层验收（须死文档声明） | 用户硬约束 + Change A 先例 | 运行时不生效被误读为已生效 | revision + 台账/报告显式声明 | 主 Agent | open | 2026-12-15 |
| A4 | 跨能力交互 IX1–IX5 覆盖本 change 业务触发关系，无需额外外部系统 | 需求拆解探针 | 遗漏联动 | Phase 2 对抗复核 | product-manager | open | 2026-12-15 |
