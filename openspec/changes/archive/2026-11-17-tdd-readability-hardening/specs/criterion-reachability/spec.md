# Delta: criterion-reachability

## ADDED Requirements

### R4 收口行核对子命令的可达性

凡新增「Refactor 收口行」形状判据，**必须**同时接进：① 执行文档命令表；② Phase 3 出口检查项。入口①由既有命令表完整性机械核覆盖；入口②以 Phase 3 检查项可检索子命令名为准（入口②仍无通用机械映射——原理上限登记不变）。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| V9-R4-1 | 收口行核对双入口 | 检索 + commands | 子命令∈命令表；Phase 3 检查项可检索到该名 | Phase 2 / Phase 3 | fatal |

## Definition of Done

- [ ] 命令表含 `refactor-log`
- [ ] Phase 3 出口检查项含 `refactor-log`
- [ ] **运行时副本已同步，且其派生标记的 `revision` 已更新**（引用 doc-config / tdd-loop-readability DoD）

## Test Strategy

### 双向样本

- **`G-V9-R4-1`**：双入口均含 `refactor-log` ⇒ 通过。
- **`B-V9-R4-1`**：删去 Phase 3 检查项中的该名 ⇒ 不通过。

### 既有缺口登记

- 入口②通用机械映射仍未定义（原理上限；触发 = 下一次「判据未接进检查项」复发时）。
