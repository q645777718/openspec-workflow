# Tasks: criterion-reachability

**Change**: `criterion-reachability`  **Status**: designed  **对应契约**: `execution-contract.md`

> 执行顺序 = `T01 → T02 → T03`（串行）。

## 1. 实现
### 1.1 接线：命令表 + Phase 2 检查项 `[T01]`
- [ ] 命令表补齐 `specs` / `workpad` / `reports` / `scope` 四行。
- [ ] Phase 2 检查项增设闭包核对条目并指向 `scope` 子命令。
### 1.2 校验器 `commands` 子命令 `[T02]`
- [ ] 动态提取子命令集合，与命令表行集合求双向差集并判定。
- [ ] 接入全量入口；selftest 补正反夹具（自带数据）。
### 1.3 规则层可达性义务 `[T03]`
- [ ] 声明两入口义务。
- [ ] 如实登记"入口②暂无机械判据"（含触发条件），无伪装表述。

## 2. 交付前总核对
- [ ] `python3 scripts/verify.py all` 全绿；量具夹具条数 = 源码条数。
- [ ] 4 个新增验证项双向样本成对。
