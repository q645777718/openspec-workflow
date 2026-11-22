# 验收样本集：tdd-readability-hardening

**作者角色**：`testing-acceptance-author`  
**对照**：`equivalence-inventory.md` + specs Validation Matrix

## 样本表

| 样本 ID | 输入构造（可复造） | 预期 | 映射 |
|---------|-------------------|------|------|
| G-TLR-R1-1 | 规则层含「有意覆盖」+「Refactoring is not part of the loop」点名；不动上游 tdd | 覆盖核通过；skills 对 tdd 无改动 | D2 |
| B-TLR-R1-1 | 临时删去 AGENTS 覆盖节（种红后恢复） | 检索覆盖句失败 | D2 |
| G-TLR-R2-1 | 台账 Refactor 收口表含 T01 `done(合并重复辅助说明)` | refactor-log PASS | D1 |
| B-TLR-R2-1 | 收口行仅 `done` 无括号自述，或缺 T01 行 | refactor-log FAIL | D1 |
| G-TLR-R3-1 | 命令表与 Phase 3 检查项均含 `refactor-log` | 双入口通过 | D4 |
| B-TLR-R3-1 | 从 Phase 3 检查项删去 `refactor-log`（种红后恢复） | 可达性/规程核失败 | D4 |
| G-TLR-R4-1 | `.opencode/skills/tdd-readability/SKILL.md` 存在；pinned 清单无该 slug | PASS | D3 |
| B-TLR-R4-1 | 重命名/删除 companion 目录（种红后恢复） | refactor-log FAIL | D3 |
| G-TLR-R5-1 | companion 或 WORKFLOW 含 ≥8 / ≥3 与 advisory | advisory 核对通过 | D6 |
| B-TLR-R5-1 | 将软预算写成「G3 fatal 因构造参数」 | 质检记 advisory fail | D6 |
| G-V4-R2-1 | 文案与 allowlist 为 33/4 | skill-count PASS | D5 |
| B-V4-R2-1 | 文案写「32 个技能」而 allowlist 已是 33 | skill-count FAIL | D5 |
| G-V2-R12-1 | Phase 3 出口含 Refactor 收口 fatal | 通过 | — |
| B-V2-R12-1 | 删除该检查项 | 不通过 | — |
| G-V9-R4-1 | 同 G-TLR-R3-1 | 通过 | D4 |
| B-V9-R4-1 | 同 B-TLR-R3-1 | 不通过 | D4 |
| G-HB-R4-1 | pinned 无 tdd-readability | 通过 | D3 |
| B-HB-R4-1 | pinned 误加 tdd-readability | 不通过 | D3 |

## 边界类

规程类 change → 目标系统边界类 **N/A**（理由见 tdd-loop-readability spec）。
