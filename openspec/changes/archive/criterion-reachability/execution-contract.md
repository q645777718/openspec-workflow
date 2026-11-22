# Execution Contract: criterion-reachability

**Change**: `criterion-reachability`
**Status**: ready-for-agent
**Owner**: Phase 1 `engineering-software-architect`
**执行者**: 本 change 的 **3 张 ticket 全部为 `—`**（纯规则 / 文档 / 脚本类）
**输入**: 提案（含 §6 源条目清单与 §7 全量映射表）、设计说明、1 份规约

## 0. 切片说明
文件不相交、全程串行：`T01 → T02 → T03`。

## 1. T01 — 接线：命令表与 Phase 2 检查项 `R1`、`R2`
- **What it delivers**: ① 执行文档的命令表补齐 4 行（`specs` / `workpad` / `reports` / `scope`）；② Phase 2 检查项增设闭包核对条目并指向 `scope` 子命令
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: `—`
- **attempt**: 0
- **implementation notes**: 命令表补的是**已存在但未被列出**的入口 —— 其中 `specs` 是改动前就缺的，`workpad` / `reports` 是 `declaration-integrity` 的 T07 要求过却未达成的，`scope` 是本轮新增的。**不新增子命令**，只接线。
- **Acceptance criteria**:
  - [ ] 命令表含全部子命令（`V9-R1-1` 通过）
  - [ ] Phase 2 检查项段可检索到 `scope`（`V9-R2-1` 通过）

## 2. T02 — 校验器新增 `commands` 子命令 `R1`
- **What it delivers**: 新子命令：**动态提取**校验器的子命令集合与命令表的行集合，求双向差集并判定；接入全量入口；selftest 补正反夹具（自带合成 change，不依赖真实 change）
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: `—`
- **attempt**: 0
- **implementation notes**: **左集合必须动态提取** —— 硬编码会使判据在新增子命令时漏检（它比的仍是旧清单）。夹具须自带数据。
- **Acceptance criteria**:
  - [ ] 子命令可用并接入全量入口
  - [ ] 左集合为动态提取（可复造：新增一个子命令后该判据应报不匹配）
  - [ ] selftest 含正反夹具且全部被抓、好样本全过
  - [ ] `V9-R1-1` 通过

## 3. T03 — 规则层声明判据可达性义务 `R3`
- **What it delivers**: 规则文档声明可达性义务（新增判据须同时接进命令表与所指阶段的检查项段），并**如实登记**"入口②暂无机械判据"这一限制（含触发条件），**不得**表述为已完整覆盖
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: `—`
- **attempt**: 0
- **implementation notes**: 该限制的登记方式沿用既有范式（原理上限的显式登记；禁止伪装为已覆盖）。
- **Acceptance criteria**:
  - [ ] 义务声明存在（两入口齐备）
  - [ ] 上限登记含"仅入口①有机械判据"与触发条件；无伪装表述
  - [ ] `V9-R3-1` 通过

## 4. 集成与验收
- [ ] `python3 scripts/verify.py all` 全绿
- [ ] 量具自证：好样本全过 + 全部夹具被抓，且**夹具运行条数 = 源码条数**
- [ ] `commands` 子命令判定通过；专家数 13 / 阶段数 6 / 词汇表计数未变
- [ ] 运行时副本同步，或按降级条件显式声明"运行时不生效"
