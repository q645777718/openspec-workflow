# Execution Contract: edge-case-test-quality

**Change**: `edge-case-test-quality`
**Status**: designed（Phase 1 产出；Phase 3 按 blocking edges 顺序逐张串行执行）
**对应 tasks**: `tasks.md`（同 change 目录）

> 本契约的 ticket 与 `tasks.md` 的 `[Txx]` 一一对应。**执行者一律为 `—`**（本 change 无非代码 ticket，由主 Agent 执行）。
> 串行语义：按 blocking edges 顺序逐张推进；**任何 ticket 不得声明"可并行"**。

---

## Ticket 表

| ID | Title | What it delivers | Blocked by | Status | attempt | Acceptance criteria |
|----|-------|------------------|-----------|--------|---------|---------------------|
| T01 | `test-quality` 规约 + 3 条新术语 | `specs/test-quality/spec.md`（R1–R5 + AC + DoD + Test Strategy + 双向样本 + 矩阵）；词汇表新增 `边界类` / `极端场景` / `可证伪证据（测试）` | — | ready-for-agent | 0 | `V10-R1-1`…`V10-R5-1`、`V10-X-1` 全通过；矩阵 R↔V 差集为空；无路径与代码片段 |
| T02 | `gate-quality` 增列 + 规则层/执行层接线 | delta R8 + `AC11` + `V2-R8-1` 及其样本；执行文档 Phase 1/2/3/4 与出口条件；规则文档门禁分级段 | T01 | ready-for-agent | 0 | `V2-R8-1` 通过；Phase 3 出口 `fatal` 项 = 5；清单未复制类名；三数不变（13 / 6 / 24） |
| T03 | 校验器 `test-quality` 子命令 + 坏样本 | 判定清单齐备 / R↔E 差集 / 证据行存在；selftest 坏样本；命令表行（可达性义务） | T02 | ready-for-agent | 0 | `verify.py all` 与 `selftest` 全绿；3 条坏样本均被抓住；命令表列全子命令 |
| T04 | 不变量清单措辞登记 | 登记新判据的落点（仅改措辞） | T03 | ready-for-agent | 0 | 未定义新类目；类目权威仍为 `test-quality` |
| T05 | 集成验收 | 见 tasks.md §4（自举核对 / 反例演练 / 样本核对 / 基准哈希） | T04 | ready-for-agent | 0 | 反例演练 4 项均按预期（应 `FAIL` 的 `FAIL`）；R↔V 自查为空 |
| T06 | 运行时副本同步 | 派生标记 `revision` 更新（**需用户授权**；未授权按降级条件） | T05 | ready-for-agent | 0 | 两份副本逐字节一致；标记 = 复算值；未授权则显式声明"运行时不生效" |

---

## implementation notes

- **per-ticket 超时预算声明**：默认 30 min（下限）；T03（校验器 + 坏样本）为宽粒度 ticket，声明 **60 min**。
- **T01 / T02 的文件集合不相交的说明**：T02 触及 `gate-quality` delta 与规则层 / 执行层；T01 触及 `test-quality` 与词汇表。**文件不相交仅用于降低耦合，不构成并发授权**（本阶段串行推进）。
- **落点纪律**：边界类类名的**唯一权威落点 = T01 的 `test-quality` 规约**；T02 各处只引用类目 ID，不列举类名。
- **与 `tdd` 技能的分工**（防误读为冲突）：技能决定**范围**（测哪些 seam），本 change 决定**深度**（认可的 seam 上覆盖哪些边界类）。两者分属不同维度，不构成"同一事实两个值"。
- **归档**：T06 之后进入 Phase 5（`engineering-technical-writer` 执行），含 `gate-quality` 共享规约由 `synced` 更新为新内容指纹。
