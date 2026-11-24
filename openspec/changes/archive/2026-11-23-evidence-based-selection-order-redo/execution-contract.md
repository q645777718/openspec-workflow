# Execution Contract: evidence-based-selection-order-redo

**Change**: `evidence-based-selection-order-redo`
**Status**: in-progress
**Owner**: engineering-backend-architect

> implement-trace：本 change 含实现票；下列 T00–T04 均填三块。

> W0 N/A — 无多进程部署拓扑变更；量具自证，不设 Walking Skeleton 票。


### T00 — 模板确认

- **Title**: 模板确认
- **What it delivers**: §0/design列/fitness指针已齐（预落承接）
- **Blocked by**: —
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `templates/selection-matrix.md`
  - `templates/design.md`
  - `templates/architecture-fitness.md`
  - `docs/examples/order-export/selection-matrix.md`
- **AS refs**: AS-SO, AS-EXT, AS-LOCAL
- **implementation notes**: 确认预落物符合指令；样例候选补沿用/最小扩展
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py selection-order` 为形状核对入口
- **复用实现**：`scripts/verify.py:3731` 附近 `check_implement_trace` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析 selection-matrix §0 四步
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删 §0 → selection-order FAIL」+ 红输出指针 `evidence/selection/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `selection-order`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`selection-order` 子命令与 §0 接线
- **可读性维护任务**：把「③ 改变」改为必须完整短语「改变哪个选择」时，应改哪里：`check_selection_order` ③ 分支；保留 advisory；跑 `verify.py selection-order --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板四步固定 + 词汇表三术语）

### T01 — 校验器

- **Title**: 校验器
- **What it delivers**: check_selection_order + selftest 三坏样本
- **Blocked by**: T00
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: AS-SO, AS-EXT, AS-LOCAL
- **implementation notes**: 八件套①–⑤⑦
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py selection-order` 为形状核对入口
- **复用实现**：`scripts/verify.py:3731` 附近 `check_implement_trace` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析 selection-matrix §0 四步
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删 §0 → selection-order FAIL」+ 红输出指针 `evidence/selection/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `selection-order`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`selection-order` 子命令与 §0 接线
- **可读性维护任务**：把「③ 改变」改为必须完整短语「改变哪个选择」时，应改哪里：`check_selection_order` ③ 分支；保留 advisory；跑 `verify.py selection-order --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板四步固定 + 词汇表三术语）

### T02 — 规则接线

- **Title**: 规则接线
- **What it delivers**: WORKFLOW ①″+命令表+Phase2项；AGENTS advisory11；glossary三术语
- **Blocked by**: T01
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `WORKFLOW.md`
  - `AGENTS.md`
  - `docs/glossary.md`
- **AS refs**: AS-SO, AS-EXT, AS-LOCAL
- **implementation notes**: 双入口
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py selection-order` 为形状核对入口
- **复用实现**：`scripts/verify.py:3731` 附近 `check_implement_trace` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析 selection-matrix §0 四步
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删 §0 → selection-order FAIL」+ 红输出指针 `evidence/selection/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `selection-order`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`selection-order` 子命令与 §0 接线
- **可读性维护任务**：把「③ 改变」改为必须完整短语「改变哪个选择」时，应改哪里：`check_selection_order` ③ 分支；保留 advisory；跑 `verify.py selection-order --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板四步固定 + 词汇表三术语）

### T03 — 本 change 产物

- **Title**: 本 change 产物
- **What it delivers**: selection-matrix §0 + evidence
- **Blocked by**: T02
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `scripts/verify.py`
  - `templates/selection-matrix.md`
  - `templates/design.md`
  - `templates/architecture-fitness.md`
  - `WORKFLOW.md`
  - `AGENTS.md`
  - `docs/glossary.md`
  - `docs/examples/order-export/selection-matrix.md`
  - `openspec/changes/evidence-based-selection-order-redo/selection-matrix.md`
  - `openspec/changes/evidence-based-selection-order-redo/specs/evidence-based-selection-order-redo/spec.md`
  - `openspec/changes/evidence-based-selection-order-redo/execution-contract.md`
  - `openspec/changes/evidence-based-selection-order-redo/evidence/selection/selection-order-out.txt`
  - `openspec/changes/evidence-based-selection-order-redo/evidence/selection/selftest-catch.txt`
  - `openspec/changes/evidence-based-selection-order-redo/evidence/selection/commands-out.txt`
- **AS refs**: AS-SO, AS-EXT, AS-LOCAL
- **implementation notes**: DoD 本 change 绿
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py selection-order` 为形状核对入口
- **复用实现**：`scripts/verify.py:3731` 附近 `check_implement_trace` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析 selection-matrix §0 四步
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删 §0 → selection-order FAIL」+ 红输出指针 `evidence/selection/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `selection-order`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`selection-order` 子命令与 §0 接线
- **可读性维护任务**：把「③ 改变」改为必须完整短语「改变哪个选择」时，应改哪里：`check_selection_order` ③ 分支；保留 advisory；跑 `verify.py selection-order --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板四步固定 + 词汇表三术语）

### T04 — 收口归档

- **Title**: 收口归档
- **What it delivers**: INDEX + archive + revision
- **Blocked by**: T03
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `runtime-skills/sdd/SKILL.md`
  - `runtime-skills/workflow-conductor/SKILL.md`
- **AS refs**: AS-SO, AS-EXT, AS-LOCAL
- **implementation notes**: 规则变更 DoD
- **Acceptance criteria**:
  - [x] 交付完成

#### 改前读路径（必填）

- **CodeGraph**：N/A: 本票改规则集模板/校验器，无目标仓业务调用图；以 `rg`/`python3 scripts/verify.py selection-order` 为形状核对入口
- **复用实现**：`scripts/verify.py:3731` 附近 `check_implement_trace` 的 advisory 形状 + selftest 坏样本模式；复用 Report/_advisory_status；必须改变为解析 selection-matrix §0 四步
- **静态图盲区**：N/A: 无 Spring/MQ/DB 迁移

#### 改中走真实入口（必填）

- **失败用例（调用方）**：selftest「删 §0 → selection-order FAIL」+ 红输出指针 `evidence/selection/selftest-catch.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` → PASS；失败 1 次 selftest 三坏样本 → 抓住
- **改接口**：N/A: 未改对外业务接口；新增子命令 `selection-order`
- **改状态**：N/A: 无持久化状态

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：`selection-order` 子命令与 §0 接线
- **可读性维护任务**：把「③ 改变」改为必须完整短语「改变哪个选择」时，应改哪里：`check_selection_order` ③ 分支；保留 advisory；跑 `verify.py selection-order --strict` + selftest
- **只能靠原作者讲解**：可独立完成（模板四步固定 + 词汇表三术语）


