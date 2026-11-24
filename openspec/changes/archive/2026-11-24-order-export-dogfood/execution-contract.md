# Execution Contract: order-export-dogfood

**Change**: `order-export-dogfood`
**Status**: in-progress
**Owner**: engineering-backend-architect
**输入**: proposal.md、design.md、规约、acceptance-samples.md
**范围权威**: Phase 0 对齐记录
**Blocked by（change 级）**: —
**HITL 载荷**: `APPROVED`
**角色锁**：Phase 3 禁止静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

> implement-trace：本 change 含实现票；下列 T01–T04 均填三块。

## 0. 切片说明

- 串行推进；无并行派发。
- W0 N/A：无可部署骨架，最小路径 = happy path 测试。
- 无跨 FE/BE 契约，不设联调回修。

## 1. W0 — Walking Skeleton / Viability Spike

W0 N/A — 纯函数参考实现，无多进程骨架；最小可运行路径由 T02 的 happy path 测试承担。

## 2. T01 — 参考实现

- **Title**: 参考实现
- **What it delivers**: 筛选、投影、CSV 编码、容量、超时、状态版本、审计
- **Blocked by**: —
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `examples/order_export/order_export.py`
- **AS refs**: AS-FILTER-01, AS-FIELD-01, AS-ENC-01, AS-PII-01, AS-CAP-01, AS-FAIL-01, AS-CONC-01, AS-AUDIT-01, AS-STALE-01
- **implementation notes**: 纯标准库；错误码 400/403/408/413
- **Acceptance criteria**:
  - [x] 8 条 REQ 均有实现路径
  - [x] 无第三方依赖

#### 改前读路径（必填）

- **CodeGraph**：N/A: 新增示例模块，无既有调用图；以 `rg "order_export" examples/` 为入口
- **复用实现**：`docs/examples/order-export/architecture.md:1` 的导出语义与列清单；复用其字段与错误码，必须改为可执行纯函数
- **静态图盲区**：N/A: 无 DB/HTTP 装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：PII 无权限 / 100001 行 / 31s deadline 均先红；红输出指针 `evidence/test-results.md`
- **实现后**：正常 1 次 `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests` → 19 passed；失败 1 次定向变异 → T-STALE FAIL
- **改接口**：新增模块级 `export_csv` / `apply_status_update` / `TenantSemaphore`
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：参考实现与错误码
- **可读性维护任务**：新增 PII 字段时，改哪里：`PII_FIELDS` + 投影测试；保留 403 语义；跑全量 unittest
- **只能靠原作者讲解**：可独立完成

## 3. T02 — 测试与变异

- **Title**: 测试与变异
- **What it delivers**: 19 个 unittest + 定向变异脚本
- **Blocked by**: T01
- **Status**: done
- **执行者**: testing-integration
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `examples/order_export/tests/test_order_export.py`
  - `scripts/dogfood-order-export-mutation.py`
- **AS refs**: AS-FAIL-01, AS-STALE-01
- **implementation notes**: 变异只改版本守卫，跑指定用例
- **Acceptance criteria**:
  - [x] 19 个测试全绿
  - [x] 变异指定用例变红

#### 改前读路径（必填）

- **CodeGraph**：N/A: 测试新增，无调用图；以 `rg "test_" examples/order_export/tests` 为入口
- **复用实现**：`examples/order_export/order_export.py:1` 的公开函数；复用模块 API，必须补边界与变异覆盖
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：变异后 `test_stale_status_does_not_overwrite_new` 红；红输出指针 `evidence/mutation/mutation-out.txt`
- **实现后**：正常 1 次全量 unittest → 19 passed；失败 1 次变异脚本 → 指定用例 FAIL
- **改接口**：N/A: 不改模块接口
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：测试与变异脚本
- **可读性维护任务**：新增状态事件时，改哪里：`apply_status_update` + `test_stale...`；保留版本单调；跑变异脚本
- **只能靠原作者讲解**：可独立完成

## 4. T03 — 四判据与证据

- **Title**: 四判据与证据
- **What it delivers**: ambiguity-scan / selection-order / fault-derivation / implement-trace 实际跑通 + 全量证据
- **Blocked by**: T02
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/order-export-dogfood/specs/order-export/spec.md`
  - `openspec/changes/order-export-dogfood/evidence/**`
- **AS refs**: AS-FAIL-01, AS-AUDIT-01
- **implementation notes**: 先写证据再冻哈希
- **Acceptance criteria**:
  - [x] 四判据 PASS
  - [x] 证据含命令与输出

#### 改前读路径（必填）

- **CodeGraph**：N/A: 规则集判据，无业务调用图；以 `rg "ambiguity-scan|selection-order|fault-derivation|implement-trace" scripts/verify.py` 为入口
- **复用实现**：`scripts/verify.py:1` 的四个 advisory 子命令；复用既有形状核，必须在本 change 上实际执行
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：缺 §4′ / §0 不完整 / 无三动作时对应子命令红；红输出指针 `evidence/gates/*.txt`
- **实现后**：正常 1 次四判据全 PASS；失败 1 次临时删 §4′ → fault-derivation FAIL
- **改接口**：N/A: 不改校验器接口
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：四判据证据
- **可读性维护任务**：新增判据时，改哪里：本 change 证据 + 台账；保留命令与输出；跑全量校验
- **只能靠原作者讲解**：可独立完成

## 5. T04 — 文档与样例同步

- **Title**: 文档与样例同步
- **What it delivers**: README 新子命令与最近变更；样例 test-strategy/coverage/README 更新
- **Blocked by**: T03
- **Status**: done
- **执行者**: engineering-technical-writer
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `README.md`
  - `docs/examples/order-export/test-strategy.md`
  - `docs/examples/order-export/coverage-matrix.md`
  - `docs/examples/order-export/README.md`
- **AS refs**: AS-FILTER-01
- **implementation notes**: 只同步引导文档，不改规则层
- **Acceptance criteria**:
  - [x] README 命令块含四子命令
  - [x] 样例引用 §4′/§4″ 与三动作

#### 改前读路径（必填）

- **CodeGraph**：N/A: 文档同步，无调用图；以 `rg "ambiguity-scan|selection-order|fault-derivation|implement-trace" README.md` 为入口
- **复用实现**：`WORKFLOW.md:1` 的命令表行；复用命令事实，必须同步到引导文档
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：README 缺子命令 → 用户不可达；红输出指针 `evidence/docs/readme-grep.txt`
- **实现后**：正常 1 次 `rg` 四子命令全命中；失败 1 次删一行 → rg 缺项
- **改接口**：N/A: 不改命令
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：README 命令与最近变更、样例 §4′ 指针
- **可读性维护任务**：新增子命令时，改哪里：README 命令块 + 最近变更；保留 42 条命令事实；跑 `verify.py commands`
- **只能靠原作者讲解**：可独立完成

## 6. 闭环门闩 ticket

闭环 N/A — 无跨 seam/跨进程业务主路径；模块内 hop 由全覆盖测试承担。

## 7. 测试一体化票

- **Title**: 测试一体化
- **执行者**: testing-integration
- **DoD 层**: L1
- **AS refs**: AS-FAIL-01, AS-STALE-01
- **Acceptance criteria**:
  - [x] 19 个测试已执行（命令+输出）
  - [x] 故障推导表已齐；反向验证抓住
  - [x] 未自填 verified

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
- [x] Pass-state：每张 done 票有命令+输出
- [x] Maker ≠ Checker：未自填 verified
- [x] WIP=1
- [x] 联调迭代槽 N/A
