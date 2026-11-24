# Execution Contract: verify-summary-not-evaluated

**Change**: `verify-summary-not-evaluated`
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
- W0 N/A：无可部署骨架。
- 无跨 FE/BE 契约，不设联调回修。
- 分段归属：5 项混合检查在活动态归业务段；无活动 change 时以 `<name>-wiring` 归 OpenSpec 段，只核仓库接线；`standards` 恒为仓库级。

## 1. W0 — Walking Skeleton / Viability Spike

W0 N/A — 单文件 CLI 工具，无多进程骨架；最小可运行路径由 T02 的内存 Report 夹具承担。

## 2. T01 — 汇总三态与退出码

- **Title**: 汇总三态与退出码
- **What it delivers**: 分组三态、退出码 0/1/2、JSON segments、空闲态 SKIP
- **Blocked by**: —
- **Status**: done
- **执行者**: engineering-backend-architect
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: AS-TRI-01, AS-NEV-01, AS-EXIT-01, AS-JSON-01
- **implementation notes**: 单一判定源；不改 per-check 与命令表
- **Acceptance criteria**:
  - [x] 三态与退出码符合规约
  - [x] 空闲态业务段全 SKIP

#### 改前读路径（必填）

- **CodeGraph**：N/A: 单文件仓库自带校验器，无代码图谱索引；以 `rg "class Report|def print_summary|def emit_json" scripts/verify.py` 为入口
- **复用实现**：`scripts/verify.py:186` 的 Report 行模型与 `scripts/verify.py:186` 附近的 json_payload；复用既有 rows 结构，必须改为单一三态判定
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：空业务组仍打印 pass、JSON 无 segments、FAIL 与未评估并存返回 0 —— 均先红；红输出指针 `evidence/test-results.md`
- **实现后**：正常 1 次 `python3 scripts/verify.py selftest` → 分组三态断言 PASS；失败 1 次定向变异 → selftest 红
- **改接口**：Report 新增 `_segment` / `segments` / `overall_status` / `exit_code`
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：分组三态与空闲态 SKIP 分支
- **可读性维护任务**：新增检查项时，改哪里：只需加入 ALL_CHECKS 与段集合；保留三态判定单点；跑 `python3 scripts/verify.py selftest`
- **只能靠原作者讲解**：可独立完成

## 3. T02 — 量具自证

- **Title**: 量具自证
- **What it delivers**: 空组 / 全 SKIP / FAIL / 全空 / JSON 对齐断言 + 变异脚本
- **Blocked by**: T01
- **Status**: done
- **执行者**: testing-integration
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `scripts/verify.py`
  - `scripts/mutation-verify-summary.py`
- **AS refs**: AS-SELF-01
- **implementation notes**: 夹具用真实检查名，不依赖当前活动 change
- **Acceptance criteria**:
  - [x] 五类断言全绿
  - [x] 变异被抓住

#### 改前读路径（必填）

- **CodeGraph**：N/A: 测试新增，无调用图；以 `rg "R1b|分组三态" scripts/verify.py` 为入口
- **复用实现**：`scripts/verify.py:5350` 附近的既有 selftest 结构；复用其夹具与输出捕获，必须新增三态用例
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：未实现三态时新用例红；变异后「分组三态用例失败」红；红输出指针 `evidence/gates/mutation.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py selftest` → 退出 0；失败 1 次 `python3 scripts/mutation-verify-summary.py` → 变异运行退出 1
- **改接口**：N/A: 不改模块接口
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：五类断言与变异脚本
- **可读性维护任务**：新增分组时，改哪里：tri_cases 增加一案；保留 JSON 对齐断言；跑 selftest 与变异脚本
- **只能靠原作者讲解**：可独立完成

## 4. T03 — 文档与副本

- **Title**: 文档与副本
- **What it delivers**: 四份规则层文档新语义 + 运行时副本 revision
- **Blocked by**: T02
- **Status**: done
- **执行者**: engineering-technical-writer
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `AGENTS.md`
  - `WORKFLOW.md`
  - `docs/glossary.md`
  - `README.md`
  - `runtime-skills/sdd/SKILL.md`
  - `runtime-skills/workflow-conductor/SKILL.md`
- **AS refs**: AS-DOC-01, AS-COPY-01
- **implementation notes**: 规则集先冻结，副本后同步
- **Acceptance criteria**:
  - [x] 四份文档均含 NOT EVALUATED 语义
  - [x] revision / copies PASS

#### 改前读路径（必填）

- **CodeGraph**：N/A: 文档同步，无调用图；以 `rg -n "SKIP 不计通过|退出码" AGENTS.md WORKFLOW.md docs/glossary.md README.md` 为入口
- **复用实现**：`docs/glossary.md:1` 的术语条目形状；复用其 `_Avoid_` 纪律，必须新增 NOT EVALUATED
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：文档缺术语时 `rg` 无命中；副本未同步时 `revision` FAIL；红输出指针 `evidence/gates/revision.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py revision` → PASS；失败 1 次副本回退 → revision 报落后
- **改接口**：N/A: 不改命令
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：四份文档语义与副本 revision
- **可读性维护任务**：新增退出码语义时，改哪里：四份文档 + 两份副本；保留单点定义；跑 revision / copies
- **只能靠原作者讲解**：可独立完成

## 5. T04 — 证据与命令表守卫

- **Title**: 证据与命令表守卫
- **What it delivers**: 活动态与干净态 `all` 证据、42/42 命令表
- **Blocked by**: T03
- **Status**: done
- **执行者**: testing-integration
- **attempt**: 1
- **DoD 层**: L1
- **落地文件集**:
  - `openspec/changes/verify-summary-not-evaluated/evidence/**`
- **AS refs**: AS-GUARD-01
- **implementation notes**: 先写证据再冻哈希
- **Acceptance criteria**:
  - [x] 干净态退出 2
  - [x] 活动态业务段 pass
  - [x] commands 42/42

#### 改前读路径（必填）

- **CodeGraph**：N/A: 证据收集，无调用图；以 `rg -n "PASS=|NOT EVALUATED" openspec/changes/verify-summary-not-evaluated/evidence` 为入口
- **复用实现**：`WORKFLOW.md:1` 的命令表；复用既有 42 行事实，必须保持行数不变
- **静态图盲区**：N/A: 无外部装配

#### 改中走真实入口（必填）

- **失败用例（调用方）**：新增子命令时 commands 红；干净态仍打印 pass 时 T-NEV 红；红输出指针 `evidence/gates/commands.txt`
- **实现后**：正常 1 次 `python3 scripts/verify.py all --change verify-summary-not-evaluated` → 两组 pass；失败 1 次删除证据 → 对应检查红
- **改接口**：N/A: 不改命令
- **改状态**：N/A: 无持久化

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：无／新增：活动态与干净态证据
- **可读性维护任务**：新增证据时，改哪里：evidence/ 与 test-results；保留命令+输出；跑全量校验
- **只能靠原作者讲解**：可独立完成

## 6. 闭环门闩 ticket

闭环 N/A — 无跨 seam/跨进程业务主路径；汇总函数在单文件内。

## 7. 测试一体化票

- **Title**: 测试一体化
- **执行者**: testing-integration
- **DoD 层**: L1
- **AS refs**: AS-SELF-01, AS-EXIT-01
- **Acceptance criteria**:
  - [x] selftest 与变异已执行（命令+输出）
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
