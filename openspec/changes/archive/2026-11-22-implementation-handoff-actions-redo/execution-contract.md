# Execution Contract: implementation-handoff-actions-redo

**Change**: `implementation-handoff-actions-redo`
**Status**: reviewed
**Owner**: engineering-backend-architect
**attempt**: 1

## Tickets（串行）

### T00 — 清污染

- **Title**: 清污染
- **What it delivers**: 嵌套目录迁 quarantine
- **Blocked by**: —
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/archive/_quarantine-2026-11-22-d-nested-pollution/`
- **AS refs**: AS-R1, AS-R2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票为台账/证据收口，无目标仓业务调用图；以 `python3 scripts/verify.py workpad` 与 `all` 为核对入口
- **复用实现**：`scripts/verify.py:3740` + 复用 `check_implement_trace`/ambiguity advisory 模式与 sync-fix 采证纪律；必须改变为真环境戳与 FAIL=0 证据
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：原 D `evidence/verify-all.txt` workpad FAIL + 红指针（归档只读）
- **实现后**：正常 1 次 `python3 scripts/verify.py all --change implementation-handoff-actions-redo` → FAIL=0；失败 1 次（故意错哈希）→ workpad FAIL（见 selftest/本地探针）
- **改接口**：N/A: 未改对外业务接口
- **改状态**：N/A: 无持久化业务状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：redo 归档与 INDEX 遗留行
- **可读性维护任务**：若再出现「证据 FAIL 但台账 pass」，应改哪里：采证顺序（先证据后写哈希）；保留归档只读；跑 `verify.py workpad --change …`
- **只能靠原作者讲解**：可独立完成

### T01 — 形状

- **Title**: 形状
- **What it delivers**: proposal/tasks/QC/review
- **Blocked by**: T00
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/implementation-handoff-actions-redo/proposal.md`
- **AS refs**: AS-R1, AS-R2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票为台账/证据收口，无目标仓业务调用图；以 `python3 scripts/verify.py workpad` 与 `all` 为核对入口
- **复用实现**：`scripts/verify.py:3740` + 复用 `check_implement_trace`/ambiguity advisory 模式与 sync-fix 采证纪律；必须改变为真环境戳与 FAIL=0 证据
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：原 D `evidence/verify-all.txt` workpad FAIL + 红指针（归档只读）
- **实现后**：正常 1 次 `python3 scripts/verify.py all --change implementation-handoff-actions-redo` → FAIL=0；失败 1 次（故意错哈希）→ workpad FAIL（见 selftest/本地探针）
- **改接口**：N/A: 未改对外业务接口
- **改状态**：N/A: 无持久化业务状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：redo 归档与 INDEX 遗留行
- **可读性维护任务**：若再出现「证据 FAIL 但台账 pass」，应改哪里：采证顺序（先证据后写哈希）；保留归档只读；跑 `verify.py workpad --change …`
- **只能靠原作者讲解**：可独立完成

### T02 — 台账

- **Title**: 台账
- **What it delivers**: 真戳+冻结哈希
- **Blocked by**: T01
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/implementation-handoff-actions-redo/human-brief.md`
- **AS refs**: AS-R1, AS-R2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票为台账/证据收口，无目标仓业务调用图；以 `python3 scripts/verify.py workpad` 与 `all` 为核对入口
- **复用实现**：`scripts/verify.py:3740` + 复用 `check_implement_trace`/ambiguity advisory 模式与 sync-fix 采证纪律；必须改变为真环境戳与 FAIL=0 证据
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：原 D `evidence/verify-all.txt` workpad FAIL + 红指针（归档只读）
- **实现后**：正常 1 次 `python3 scripts/verify.py all --change implementation-handoff-actions-redo` → FAIL=0；失败 1 次（故意错哈希）→ workpad FAIL（见 selftest/本地探针）
- **改接口**：N/A: 未改对外业务接口
- **改状态**：N/A: 无持久化业务状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：redo 归档与 INDEX 遗留行
- **可读性维护任务**：若再出现「证据 FAIL 但台账 pass」，应改哪里：采证顺序（先证据后写哈希）；保留归档只读；跑 `verify.py workpad --change …`
- **只能靠原作者讲解**：可独立完成

### T03 — 证据

- **Title**: 证据
- **What it delivers**: all/strict COMMAND
- **Blocked by**: T02
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/implementation-handoff-actions-redo/evidence/**`
- **AS refs**: AS-R1, AS-R2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票为台账/证据收口，无目标仓业务调用图；以 `python3 scripts/verify.py workpad` 与 `all` 为核对入口
- **复用实现**：`scripts/verify.py:3740` + 复用 `check_implement_trace`/ambiguity advisory 模式与 sync-fix 采证纪律；必须改变为真环境戳与 FAIL=0 证据
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：原 D `evidence/verify-all.txt` workpad FAIL + 红指针（归档只读）
- **实现后**：正常 1 次 `python3 scripts/verify.py all --change implementation-handoff-actions-redo` → FAIL=0；失败 1 次（故意错哈希）→ workpad FAIL（见 selftest/本地探针）
- **改接口**：N/A: 未改对外业务接口
- **改状态**：N/A: 无持久化业务状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：redo 归档与 INDEX 遗留行
- **可读性维护任务**：若再出现「证据 FAIL 但台账 pass」，应改哪里：采证顺序（先证据后写哈希）；保留归档只读；跑 `verify.py workpad --change …`
- **只能靠原作者讲解**：可独立完成

### T04 — 对齐归档

- **Title**: 对齐归档
- **What it delivers**: INDEX/progress/archive
- **Blocked by**: T03
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/specs/INDEX.md`
  - `.superpowers/progress.md`
- **AS refs**: AS-R1, AS-R2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票为台账/证据收口，无目标仓业务调用图；以 `python3 scripts/verify.py workpad` 与 `all` 为核对入口
- **复用实现**：`scripts/verify.py:3740` + 复用 `check_implement_trace`/ambiguity advisory 模式与 sync-fix 采证纪律；必须改变为真环境戳与 FAIL=0 证据
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：原 D `evidence/verify-all.txt` workpad FAIL + 红指针（归档只读）
- **实现后**：正常 1 次 `python3 scripts/verify.py all --change implementation-handoff-actions-redo` → FAIL=0；失败 1 次（故意错哈希）→ workpad FAIL（见 selftest/本地探针）
- **改接口**：N/A: 未改对外业务接口
- **改状态**：N/A: 无持久化业务状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：redo 归档与 INDEX 遗留行
- **可读性维护任务**：若再出现「证据 FAIL 但台账 pass」，应改哪里：采证顺序（先证据后写哈希）；保留归档只读；跑 `verify.py workpad --change …`
- **只能靠原作者讲解**：可独立完成

## W0 — Walking Skeleton

- **DoD 层**: L3
W0 N/A — 无跨进程；量具自证。

## 闭环门闩

闭环 N/A — 无跨 seam 业务主路径。

## 测试一体化

N/A — 以 verify all/workpad 为量具。

## 发布校验

N/A — 未声明发版。
