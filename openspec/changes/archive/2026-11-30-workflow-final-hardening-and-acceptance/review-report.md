# Review Report: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**Fixed point**: 工作区（基于 `66d909f`，含未提交改动；`git diff 66d909f -- scripts tests` + 未跟踪新文件）
**审核范围**: 复核 attempt 2 遗留的两处窄口径阻塞（B1 legacy 来源可审计性；B2 architecture-fitness 命令可执行性与证据计数）
**结论**: `pass`
**返工模式**：`—`
**attempt**: `3`
**被审产物集**: `scripts/wf/capabilities.py`、`tests/test_final_hardening.py`、`openspec/changes/workflow-final-hardening-and-acceptance/{architecture-fitness.md,evidence/cost-governance-results.json}`

> 本次复核实测（本审查独立执行）：
> - B1 前缀白名单：`README.md` / `scripts/workflow_run.py` → 仍强制（`enabled=True`）；`docs/adr/0001-…md` / `openspec/changes/archive/…` → 允许降级（`enabled=False`）。
> - B2 命令：`python3 -m unittest tests.test_final_hardening.AuditEvidenceTests` → **Ran 3 tests OK**；`python3 -m unittest tests.test_final_hardening.CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget` → **Ran 1 test OK**。
> - 定向：`python3 -m unittest tests.test_final_hardening` → **Ran 33 tests OK**（含新增 `test_legacy_source_outside_allowed_roots_is_rejected`）。
> - 全量：`python3 -m unittest discover -s tests -p 'test_*.py'` → **Ran 459 tests, FAILED (failures=1, skipped=5)**（453 通过；唯一失败为既有环境项 `test_intent_sandbox`）。

---

## B1 / B2 复核结果

| 项 | attempt 2 遗留 | 本次实测 | 判定 |
|----|----------------|----------|------|
| B1 legacy 来源 | `legacy_source` 仅校验"路径存在"，`README.md` 可关闭强制能力 | `LEGACY_SOURCE_PREFIXES` 强制 `openspec/changes/archive/`、`docs/adr/`、`docs/testing/evidence/`；`README.md`→`enabled=True`、`scripts/workflow_run.py`→`enabled=True`（均拒绝并强制）；`docs/adr/…`、`openspec/changes/archive/…`→`enabled=False`（允许） | **已关闭** |
| B2 QAS 命令 | QAS-1/QAS-2 引用不存在的类名（`AttributeError`） | QAS-1=`AuditEvidenceTests`、QAS-2=`CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget`，两条命令实测均 OK；`cost-governance-results.json` 已刷新（exit 0） | **已关闭** |

---

## Standards

| # | 级别 | 位置 | 发现 | 依据 |
|---|------|------|------|------|
| S1 | 硬违规（低，遗留） | `scripts/workflow_run.py:333,355` | 变量 `committed` 只写不读（死代码）。属 advisory，不阻断。 | 坏味道·死变量 |
| S2 | 判断项（中，遗留） | `scripts/flow_gate.py:320-330,421-429` | 函数内改写 `sys.path` + 宽泛 `except: return True`（方向 fail-closed 正确）。 | 坏味道·全局副作用 / 过宽异常 |
| S3 | 判断项（低） | `scripts/wf/capabilities.py:42-95` | `_source_exists` 绝对路径分支计算了未使用的 `roots`（dead local）；`_field` 仍为手写正则。 | 坏味道·死变量 / 脆弱解析 |
| S4 | 判断项（低，遗留） | `scripts/flow_gate.py:650-683` | `_decision_check` 入口/阶段双语义密集分支。 | 坏味道·过长函数 |

### 本轴未覆盖

- **正确性缺陷**：无归属角色（规约集登记的已知空白，触发条件 = 为其设立角色的 change 被提出时）；本轴不判定。
- **安全专项测试 / 渗透测试**：本轴只做编码规范与坏味道检查，不替代（该类别无对应专项角色）。
- **性能退化判定**：仅「性能基准支援角色（只出证据、不评判）」，判定无归属角色。

---

## Spec

| # | 级别 | 位置 | 发现 | 依据 |
|---|------|------|------|------|
| SP1 | 已关闭 | `capabilities.py:88-110` + `flow_gate.py:666-683` | unset/引号 profile 按 current 强制，决策门禁未配置即拦。 | R1/R7 |
| SP2 | 已关闭（B1） | `capabilities.py:35-72` | `legacy_source` 必须命中审计来源前缀且文件存在，`legacy_reason` 非空；`README.md`/普通脚本被拒并按当前 profile 强制；新增反例测试 `test_legacy_source_outside_allowed_roots_is_rejected`。 | D2；R7；FHC-R1-2 |
| SP3 | 已关闭 | `context_governance.py:36-63` | `load_policy` 并集冻结 `fresh_context`，change 覆盖只能增不能删；隔离绕过抛 `Rejected`。 | R9；FHC-R9-1 |
| SP4 | 已关闭 | `code_assets.py:365-404` | `#` 行注释已剥离，注释提及不算复用。 | R5；FHC-R5-1 |
| SP5 | 已关闭 | `tests/test_final_hardening.py:70-92` | 两进程并发 reserve 实测（`["OK","REJECTED"]`，预留不超预算）。 | FHC-R3-3 |
| SP6 | 已关闭（B2） | `architecture-fitness.md:21-22` | QAS-1/QAS-2 改为真实可执行 unittest 选择器，实测 OK；成本证据已刷新。 | R14；证据形态 |

> 残留（advisory，不阻断）：`legacy_source` 命中前缀仅证明"指向某审计产物"，未绑定到"本变更确为该产物之后续"的精确来源哈希；已可接受为可审计降级，深度绑定可列为下轮改进（A2-residual）。

### 追踪链核对

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | pass | 16 行映射，`verify.py trace` 本 change 无报错。 |
| REQ → design / ADR / selection | pass | 每行指向 design §6/§7 与 selection-matrix；ADR 一致。 |
| REQ → task → AS / 测试 | pass（带缺口） | FH09/FH10/FH11 仍 NOT_EVALUATED（环境），acceptance-matrix 已如实登记。 |
| 测试证据 → REQ | pass | 453 通过实测复现；B1/B2 已闭环。 |

### 本轴未覆盖

- **正确性缺陷**：无归属角色（已知空白）。
- **安全专项测试 / 渗透测试**：无专项角色，本轴不替代。
- **性能退化判定**：判定无归属角色（性能基准角色只出证据）。

---

## Architecture & Risk

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | 存在 | `architecture-fitness.md` §1–§4；C1–C5/S4/QAS 命令均可执行。 |
| 高优 QAS fitness | pass | QAS-1 `AuditEvidenceTests` OK；QAS-2 并发用例 OK；QAS-3 `test_unified_decision` 可执行。 |
| Seam 影响面 | 已记录（兜底） | §3 以 `verify.py commands/guard`、`decision_ctl selfcheck` 兜底（CodeGraph DEGRADED）。 |
| ADR 一致性 | 一致 | §4 与 ADR-0004/0005/0007 无冲突。 |

### Finding

| # | 类别 | 位置 | 发现 | 依据 | 建议 |
|---|------|------|------|------|------|
| A1 | 安全 / fail-closed | `capabilities.py:88-110` + `flow_gate.py:666-683` | unset/引号 profile 按 current 强制，决策门禁未配置即拦（实测 `ok=False`）。 | R1；D1 | — |
| A2 | 安全 / 信任边界 | `capabilities.py:35-72` | legacy 来源限定审计前缀 + 存在性 + reason；普通文件被拒。残留：前缀≠精确来源绑定（advisory）。 | D2 | 可选：绑定来源哈希白名单。 |
| A3 | 安全 / 冻结约束 | `context_governance.py:36-63` | `fresh_context` 并集冻结，change 只能增不能删。 | R9 | — |
| A4 | 复用真实性 | `code_assets.py:365-404` | `#` 注释已剥离；动态/正则等低置信已在剩余风险登记。 | R5；D4 | 可选：按语言净化。 |
| A5 | 失败模式 / 成本（advisory） | `workflow_run.py:329-356` + `audit.py:257-277` | 预留按 `tokens/2` 估算、commit 不校验剩余预算：当次可超预算，`verify` 事后 FAIL、下一次 reserve 才阻断。 | R3 | 用上界 reserve 或 commit 前比对。 |
| A6 | 并发 / 数据所有权 | `tests/test_final_hardening.py:70-92` | 两进程竞争实测通过，flock 串行有效。 | FHC-R3-3；R12 | — |
| A7 | 证据可复跑 | `architecture-fitness.md:21-22` | QAS 命令已可执行；证据计数已刷新。 | R14 | — |
| A8 | 安全 / 信息泄露（低，advisory） | `workflow_ctl.py:504` | `run.json` 的 `error` 仍未经 `redact()`；当前 provider 错误不含密钥。 | 一致性 | 落盘前 `AUDIT.redact(...)`。 |

### 隔离状态

- 独立 sub-agent：是（Phase 4 新 context）
- 只读工具：是（未改源码）
- 未隔离时不得宣称独立验证 —— 本次满足

### 本轴未覆盖

- **正确性缺陷**：无归属角色（已知空白，触发条件 = 为其设立角色的 change 被提出时）。
- **安全专项测试 / 渗透测试**：本轴仅架构级检查，不替代（无专项角色）。
- **性能退化判定**：判定无归属角色（性能基准角色只出证据、不评判）。

---

## 代码质量度量

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A | 仓库无 `ruff/flake8/pylint` 配置，未跑，不伪造通过。 |
| 复杂度 | N/A | 无复杂度工具输出；S4 人工标注。 |
| 重复率 | N/A | 无 jscpd/pylint duplicate 结果。 |
| 公共 API 文档 | 判断项 | 新增/修改模块 docstring 良好。 |
| 依赖/安全 | N/A | 仅标准库。 |
| 测试计数 | 实测 | `unittest discover` = 459（453 pass / 5 skip / 1 env fail），与声一致。 |

---

## Operations Readiness

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | 低风险 | 仓库内脚本，无服务部署。 |
| Rollback | 简单 | 代码级回滚；旧 run 判 `NOT_STARTED/INCOMPLETE`，fail-closed。 |
| Observability | 部分 | run/audit/evidence/ledger 可复算；`run.json` error 未脱敏（A8，advisory）。 |
| Capacity | N/A | 无容量面。 |
| Failure modes | 已登记 | 剩余风险文档在册；A5/A8 为 advisory。 |
| Runbook | N/A | 脚本级。 |

---

## limitations

- 覆盖：当前工作区改动与本次实测。**未覆盖** FH09（真实用户 A–I）、FH10（CodeGraph 真实消费）、FH11（非 ZCode 宿主）、A01–A12（原文不在仓库）——均为 NOT_EVALUATED，不转通过。
- 未执行 OS 级崩溃注入（SIGKILL）；并发实测为两进程 `reserve` 竞争，非断电/杀进程。
- 本审查为独立静态审查 + 定向/全量复跑，未做渗透测试与性能基准。

## 结论声明

本结论只对上述覆盖范围成立；`pass` 不等于"代码没有问题"。B1（legacy 来源可审计前缀）与 B2（QAS 命令可执行 + 证据刷新）已实测关闭，未发现新阻塞，故本次判 `pass`、返工模式 `—`。遗留 A5（成本预留上界）、A8（error 未脱敏）与 S1–S4（坏味道）为 advisory，移交后续，不构成本轮阻断。
