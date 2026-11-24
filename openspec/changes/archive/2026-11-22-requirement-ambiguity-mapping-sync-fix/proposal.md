# Proposal: requirement-ambiguity-mapping-sync-fix

**Change**: `requirement-ambiguity-mapping-sync-fix`

| 项 | 内容 |
|----|------|
| 交付 | INDEX 登记；共享 status=synced；VM 分级对齐；DoD 全勾；selftest 三样本；QC 模板形状；证据含命令 |
| 不做 | 不重做能力本体；不改归档目录正文；不启动 Change D |

### 0. 扫读摘要

A 归档后 change 级检查 SKIP；补 Phase 5 同步与样本自证缺口。

### 1. Problem

G5 收口不成立：INDEX 未登记、status 未 synced、VM 与正文分级矛盾、DoD 未勾、QC 非模板形状。

### 2. Solution

活动收口 change 改共享产物 + selftest + QC/证据，不改归档只读目录。

### 3. Alternatives

就地改归档 — 否决（INDEX 只读纪律）。

### 4. Impact

共享规约索引与 ambiguity 量具自证完备度；commands 仍 39。

### 1.0 源材料条目清单

- `F1`：INDEX 同步记录+capability 清单补行
- `F2`：共享 status → synced
- `F3`：AM-R1/R2/R4 → advisory（与正文/AGENTS 对齐）
- `F4`：DoD 全勾 + 双向样本三增补
- `F5`：QC 模板形状 + 证据含完整命令（含 OPENSPEC_RUNTIME_COPIES）

### 1.1 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|--------|------|------|-----------|
| F1 | INDEX | 本次纳入 | openspec/specs/INDEX.md |
| F2 | status synced | 本次纳入 | openspec/specs/requirement-ambiguity-mapping/spec.md |
| F3 | VM 分级 | 本次纳入 | 同上 Validation Matrix |
| F4 | DoD+selftest | 本次纳入 | 同上 + scripts/verify.py |
| F5 | QC+证据 | 本次纳入 | 本 change qc-report + evidence/ |

> 原理上限登记：
> 1. **输入不可枚举**（触发条件 = 散文需求无编号）— 本轮已编号化为 F1–F5。
> 2. **源材料自身不完整**（触发条件 = 收口指令未覆盖的归档旁路缺口再次出现）— 完备上限 = 用户五条收口指令。

## 6. Explicit Non-Goals

- 不重做 A 能力本体；不改 `.opencode/skills/**`；不启动 D/B/C/E

## 7. 需求对抗清单

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 是否改归档？ | 入 Non-Goals：只读 |
| 2 | 边界 | VM 改 fatal 还是 advisory？ | 改需求：与正文一致 → advisory |
| 3 | 验收可测 | 三样本如何证明？ | selftest 必失败 |
| 4 | 歧义表述 | 见 clarify §2′：N/A（低未知收口） | 接受 |
| 5 | NFR | 是否动 revision 三文件？ | 接受假设：不动则 revision 不变 |
