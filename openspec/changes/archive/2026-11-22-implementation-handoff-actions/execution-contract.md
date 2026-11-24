# Execution Contract: implementation-handoff-actions

**Change**: `implementation-handoff-actions`
**Status**: in-progress
**Owner**: engineering-backend-architect

### T00 — 模板

- **Title**: 模板
- **What it delivers**: execution-contract 三块 + design Seams 列
- **Blocked by**: —
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `templates/execution-contract.md`
  - `templates/design.md`
- **AS refs**: AS-H1, AS-H2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py implement-trace` 为形状核对入口
- **复用实现**：`scripts/verify.py:3542` 附近 `check_ambiguity_scan` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析契约 Txx 三块
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删改前块 → implement-trace FAIL」+ 红输出指针 `evidence/handoff/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py implement-trace --change implementation-handoff-actions` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `implement-trace`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`implement-trace` 子命令与模板三块
- **可读性维护任务**：把「改前 CodeGraph」改为强制（去掉 N/A）时，应改哪里：`check_implement_trace` 改前分支；保留 advisory 分级与文档类整表 N/A；跑 `verify.py implement-trace --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板标题固定 + 词汇表三术语）

### T01 — 校验器

- **Title**: 校验器
- **What it delivers**: check_implement_trace + selftest
- **Blocked by**: T00
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: AS-H1, AS-H2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py implement-trace` 为形状核对入口
- **复用实现**：`scripts/verify.py:3542` 附近 `check_ambiguity_scan` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析契约 Txx 三块
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删改前块 → implement-trace FAIL」+ 红输出指针 `evidence/handoff/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py implement-trace --change implementation-handoff-actions` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `implement-trace`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`implement-trace` 子命令与模板三块
- **可读性维护任务**：把「改前 CodeGraph」改为强制（去掉 N/A）时，应改哪里：`check_implement_trace` 改前分支；保留 advisory 分级与文档类整表 N/A；跑 `verify.py implement-trace --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板标题固定 + 词汇表三术语）

### T02 — 规则接线

- **Title**: 规则接线
- **What it delivers**: WORKFLOW/AGENTS/glossary
- **Blocked by**: T01
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `WORKFLOW.md`
  - `AGENTS.md`
  - `docs/glossary.md`
- **AS refs**: AS-H1, AS-H2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py implement-trace` 为形状核对入口
- **复用实现**：`scripts/verify.py:3542` 附近 `check_ambiguity_scan` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析契约 Txx 三块
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删改前块 → implement-trace FAIL」+ 红输出指针 `evidence/handoff/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py implement-trace --change implementation-handoff-actions` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `implement-trace`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`implement-trace` 子命令与模板三块
- **可读性维护任务**：把「改前 CodeGraph」改为强制（去掉 N/A）时，应改哪里：`check_implement_trace` 改前分支；保留 advisory 分级与文档类整表 N/A；跑 `verify.py implement-trace --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板标题固定 + 词汇表三术语）

### T03 — 本 change 产物

- **Title**: 本 change 产物
- **What it delivers**: 契约三块 + evidence
- **Blocked by**: T02
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/implementation-handoff-actions/evidence/**`
- **AS refs**: AS-H1, AS-H2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py implement-trace` 为形状核对入口
- **复用实现**：`scripts/verify.py:3542` 附近 `check_ambiguity_scan` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析契约 Txx 三块
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删改前块 → implement-trace FAIL」+ 红输出指针 `evidence/handoff/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py implement-trace --change implementation-handoff-actions` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `implement-trace`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`implement-trace` 子命令与模板三块
- **可读性维护任务**：把「改前 CodeGraph」改为强制（去掉 N/A）时，应改哪里：`check_implement_trace` 改前分支；保留 advisory 分级与文档类整表 N/A；跑 `verify.py implement-trace --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板标题固定 + 词汇表三术语）

### T04 — 收口

- **Title**: 收口
- **What it delivers**: selftest/all + 副本
- **Blocked by**: T03
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `runtime-skills/sdd/SKILL.md`
  - `runtime-skills/workflow-conductor/SKILL.md`
- **AS refs**: AS-H1, AS-H2
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py implement-trace` 为形状核对入口
- **复用实现**：`scripts/verify.py:3542` 附近 `check_ambiguity_scan` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析契约 Txx 三块
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删改前块 → implement-trace FAIL」+ 红输出指针 `evidence/handoff/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py implement-trace --change implementation-handoff-actions` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `implement-trace`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`implement-trace` 子命令与模板三块
- **可读性维护任务**：把「改前 CodeGraph」改为强制（去掉 N/A）时，应改哪里：`check_implement_trace` 改前分支；保留 advisory 分级与文档类整表 N/A；跑 `verify.py implement-trace --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板标题固定 + 词汇表三术语）

## W0 — Walking Skeleton

- **DoD 层**: L3
W0 N/A — 无跨进程；量具自证。

## 闭环门闩

闭环 N/A — 无跨 seam 业务主路径；规则集量具变更。

## 测试一体化

N/A — 无 L2/L3 业务测；以 verify selftest 为量具。

## 发布校验

N/A — 未声明发版。
