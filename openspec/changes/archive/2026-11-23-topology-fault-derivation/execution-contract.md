# Execution Contract: topology-fault-derivation

**Change**: `topology-fault-derivation`
**Status**: in-progress
**Owner**: engineering-backend-architect
**输入**: proposal.md、design.md、规约、acceptance-samples.md（双输入：无 AS 不得开实现票）
**范围权威**: Phase 0 对齐记录（clarify / requirements-decomposition）
**Blocked by（change 级）**: —
**HITL 载荷**（仅认）: `APPROVED`
**角色锁**：Phase 3 禁止静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

> implement-trace：本 change 含实现票；下列 T01–T04 均填三块。

## 0. 切片说明

- 串行 / 并行约束：本流水线不允许并行派发；按 blocking edges 逐张推进。
- W0 优先：本 change 无跨进程骨架，W0 N/A（理由见 design）。
- 契约左移：无跨 FE/BE 或 HTTP/MQ 契约；不设联调回修。
- 禁止水平切片。

## 1. W0 — Walking Skeleton / Viability Spike

W0 N/A — 本 change 交付规则集与校验器增量，无多进程运行时骨架；最小验证由自测三负样本承担。理由与改选触发见 design「W0 走通骨架」。

## 2. T01 — 模板与指针

- **Title**: 模板与指针
- **What it delivers**: 测试策略模板的七信号与反向验证节；样本/契约指针
- **Blocked by**: —
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `templates/test-strategy.md`
  - `templates/acceptance-samples.md`
  - `templates/execution-contract.md`
- **AS refs**: AS-FD-1
- **implementation notes**: 只加固定节与指针，不复制表体
- **Acceptance criteria**:
  - [x] 模板含七信号表与反向验证表
  - [x] 样本与契约只放指针

#### 改前读路径（必填）

- **CodeGraph**：N/A: 规则集模板变更，无目标仓调用图；以 `rg "4′|反向验证" templates/` 作为形状核对入口
- **复用实现**：`scripts/verify.py:3984` 附近的既有 advisory 形状与 `_md_data_rows` 解析；复用 Report/_advisory_status，必须改为支持七信号与反向验证
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：缺七信号表 → `fault-derivation --strict` 红；红输出指针 `evidence/fault/fault-derivation-out.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py fault-derivation --change topology-fault-derivation --strict` → PASS；失败 1 次自测删 S1 → 抓住
- **改接口**：N/A: 未改对外业务接口
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：模板 §4′/§4″ 与指针
- **可读性维护任务**：新增一个信号时，改哪里：模板表追加行 + 校验器 `_FAULT_SIGNALS`；保留七行顺序；跑 `fault-derivation` 与自测
- **只能靠原作者讲解**：可独立完成

## 3. T02 — 校验器与自测

- **Title**: 校验器与自测
- **What it delivers**: 故障推导子命令、全量检查接入、三个自测负样本、表头解析修复
- **Blocked by**: T01
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: AS-FD-1, AS-FD-2
- **implementation notes**: 解析 Markdown 表时按分隔行跳过表头；默认警告
- **Acceptance criteria**:
  - [x] 子命令接入全量检查
  - [x] 三个负样本被抓住
  - [x] 标准表头不再误报

#### 改前读路径（必填）

- **CodeGraph**：N/A: 单文件校验器，无目标仓调用图；以 `rg "def check_|ALL_CHECKS|selftest" scripts/verify.py` 为入口
- **复用实现**：`scripts/verify.py:3290` 的 `_md_data_rows` 与 `_advisory_status`；复用解析与分级，必须改为正确处理带分隔行的表头
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：删已触发 S1 / flaky 断言 / 结论未抓住 → 自测红；红输出指针 `evidence/fault/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py selftest` → 三负样本全抓住；失败 1 次 `fault-derivation --strict` 对坏夹具 → FAIL
- **改接口**：新增子命令 `fault-derivation`；命令表双向差集 42/42
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：子命令、三负样本、表头解析修复
- **可读性维护任务**：新增一个负样本时，改哪里：自测 `_fd_*` 变异函数 + 断言列表；保留既有三样本；跑 `selftest`
- **只能靠原作者讲解**：可独立完成

## 4. T03 — 规则与接线

- **Title**: 规则与接线
- **What it delivers**: 规则文档警告清单、Phase 3 出口形状、执行文档命令表、词汇表术语
- **Blocked by**: T02
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `AGENTS.md`
  - `WORKFLOW.md`
  - `docs/glossary.md`
  - `scripts/invariants.json`
  - `runtime-skills/sdd/SKILL.md`
  - `runtime-skills/workflow-conductor/SKILL.md`
- **AS refs**: AS-FD-3
- **implementation notes**: 单一权威落点；运行时副本由规则集派生
- **Acceptance criteria**:
  - [x] 警告清单与 Phase 3 形状接线
  - [x] 命令表含新子命令
  - [x] 词汇表含三个术语

#### 改前读路径（必填）

- **CodeGraph**：N/A: 规则集文档变更，无目标仓调用图；以 `rg "fault-derivation" AGENTS.md WORKFLOW.md docs/glossary.md` 为入口
- **复用实现**：`scripts/verify.py:112` 的 advisory 清单与 `commands` 双向差集；复用既有接线，必须新增 `fault-derivation`
- **静态图盲区**：N/A: 无运行时装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：命令表漏行 → `commands` 红；红输出指针 `evidence/fault/commands-out.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py commands` → 42/42；失败 1 次移除命令表行 → 双向差集 FAIL
- **改接口**：规则层新增警告类与 Phase 3 形状核对项
- **改状态**：运行时副本派生标记 revision 同步

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：警告清单、Phase 3 形状、命令表、术语
- **可读性维护任务**：新增一个门禁时，改哪里：规则文档清单 + 执行文档命令表 + 词汇表；保留单一权威落点；跑 `commands`
- **只能靠原作者讲解**：可独立完成

## 5. T04 — 证据与归档

- **Title**: 证据与归档
- **What it delivers**: 可复跑证据、台账门禁记录、共享规约同步与归档
- **Blocked by**: T03
- **Status**: done
- **执行者**: engineering-technical-writer
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/topology-fault-derivation/specs/fault-derivation/spec.md`
  - `openspec/changes/topology-fault-derivation/evidence/**`
- **AS refs**: AS-FD-3
- **implementation notes**: 先写证据再冻哈希；归档只移动不就地改
- **Acceptance criteria**:
  - [x] 证据含命令行且失败数为零
  - [x] 台账门禁行可复算
  - [x] 共享规约与索引已同步

#### 改前读路径（必填）

- **CodeGraph**：N/A: 归档与文档变更，无目标仓调用图；以 `rg "fault-derivation" openspec/specs openspec/changes` 为入口
- **复用实现**：`openspec/changes/archive/2026-11-23-evidence-based-selection-order-redo/archive-report.md:1` 的归档报告与证据形状；复用结构，必须改为本 change 的 capability
- **静态图盲区**：N/A: 无运行时

#### 改中走真实入口（必填）

- **失败用例（调用方）**：先冻哈希后追加证据 → 台账 drift；红输出指针 `evidence/verify-all.txt` 的 workpad FAIL
- **实现后**：正常 1 次 `python3 scripts/verify.py all --change topology-fault-derivation` → FAIL=0；失败 1 次改动证据后复算 → drift FAIL
- **改接口**：N/A: 无业务接口
- **改状态**：归档移动 change 目录；共享规约目录新增 capability

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：证据目录、归档报告、同步报告
- **可读性维护任务**：审计本 change 时，先读 archive-report 的结论与证据指针，再复跑 `all`；保留证据命令行
- **只能靠原作者讲解**：可独立完成

## 6. 闭环门闩 ticket

闭环 N/A — 无跨 seam 业务主路径；本 change 的闭环 = 校验器接线与自测，已由 T02/T03 覆盖。

## 7. 测试一体化票

- **Title**: 测试一体化（L1）
- **执行者**: testing-integration
- **DoD 层**: L1
- **AS refs**: AS-FD-1, AS-FD-2, AS-FD-3
- **Acceptance criteria**:
  - [x] 三个负样本已执行（命令+输出）
  - [x] 故障推导表在信号触发时已齐；校验器绿
  - [x] 反向验证结论为「抓住」（证据含命令+输出）
  - [x] 未自填 `verified`

## 8. 联调回修

N/A — 无 L2/L3 联调面。

## 9. 发布校验票

N/A — 未声明发版。

## 10. 集成与验收

- [x] W0 N/A + 理由
- [x] 闭环 N/A
- [x] Non-Goals 未误完成
- [x] 边界类 R↔E 差集为空
- [x] 每个高优先级 QAS 有 fitness check
- [x] **Pass-state**：每张 done 票有命令+输出
- [x] **Maker ≠ Checker**：未自填 verified
- [x] **WIP=1**
- [x] workpad 含联调迭代槽（N/A 声明）
