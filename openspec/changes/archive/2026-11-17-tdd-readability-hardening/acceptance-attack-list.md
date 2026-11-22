# 验收对抗清单：tdd-readability-hardening

**角色**：`testing-acceptance-adversary`（Maker≠Checker）

| 攻击 ID | 缺口假设 | 严重度 | 关闭方式 | 落到样本 |
|---------|----------|--------|----------|----------|
| AT1 | Agent 同时服从 no-refactor 与 RGR | high | 显式覆盖点名 | G/B-TLR-R1-1 |
| AT2 | `refactor: done` 空话 | high | 强制非空自述 | G/B-TLR-R2-1 |
| AT3 | 新子命令未进 Phase 3 检查项 | high | 双入口 | G/B-TLR-R3-1 |
| AT4 | companion 做成 pinned 扩大安装面 | low | Non-Goals + HB-R4 | G/B-HB-R4-1 |
| AT5 | 把构造个数做成 fatal | medium | Q2/Q9 + R5 advisory | G/B-TLR-R5-1 |
| AT6 | 改上游 tdd「顺便修」导致 skills 红 | high | 禁止改字节 + skills 核 | G-TLR-R1-1 |
| AT7 | 技能数仍写 32 | high | allowlist 33 | G/B-V4-R2-1 |

活库勾选：N/A（本仓规则集；无业务仓漏测活库义务）+ 理由 = 非目标业务仓 change。
