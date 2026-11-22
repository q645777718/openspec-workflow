# Architecture Fitness: architecture-fitness-gates

**Change**: `architecture-fitness-gates`  
**用途**: 可复跑架构适应度证据（真实命令 + 落盘输出；禁止 print 占位与自指）。  
**分级**: 默认 advisory；`--strict` 升 FAIL。

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | 仅 Python 标准库 | Phase 0 | `python3 -m py_compile scripts/verify.py` | 每次实现票收口 |
| C2 | 新语义先 advisory，不升 fatal gate-id | D2 | `rg -n architecture-fitness AGENTS.md WORKFLOW.md` | 每次 T02 / G2 |
| C3 | 运行时副本派生标记与规则集 revision 对齐 | D6 | `python3 scripts/verify.py revision` | 每次归档前 |

> C1 证据：`evidence/architecture/py-compile.txt`。C2：`evidence/architecture/wire-rg.txt`。C3：`verify-runs.txt` / `verify-final.log` 中 revision PASS。

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 设计 fitness 可执行 | `python3 scripts/verify.py architecture --change architecture-fitness-gates` | 每次 G2；断言 PASS 且无不可执行 fitness | `evidence/architecture/architecture-out.txt`（含 PASS=1） |
| QAS-2 Seam 证据落盘 | `rg -n evidence/architecture openspec/changes/architecture-fitness-gates/architecture-fitness.md` | 每次收口；断言 §3 指向 evidence/architecture | `evidence/architecture/tpl-rg.txt`；本文件 §3 含 evidence/ 路径 |
| QAS-3 ADR 节可再访 | `rg -n Consequences docs/adr/0006-verify-json-summary.md` | 每次 G2；断言命中 Consequences 节 | `evidence/architecture/adr-rg.txt` |
| QAS-4 可发现 | `python3 scripts/verify.py commands` | 每次 PR；断言含 architecture-fitness 且差集空 | `evidence/architecture/commands-out.txt`（含 PASS=1） |
| QAS-5 拒假证据 | `python3 scripts/verify.py selftest` | 每次 T03；断言抓住 print 占位与自指 | `evidence/architecture/selftest-head.txt` |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S-FitTpl | 是（模板公共形状） | `rg -n architecture-fitness templates/architecture-fitness.md templates/design.md templates/review-report.md` | 命中 review 引用节与 design 纪律；完整输出见 `evidence/architecture/tpl-rg.txt` | — |
| S-FitCli | 是（校验器公共入口） | `python3 scripts/verify.py architecture --change architecture-fitness-gates` | PASS=1 FAIL=0；见 `evidence/architecture/architecture-out.txt` | — |
| S-Wire | 是（规则/配置接线） | `rg -n architecture-fitness AGENTS.md WORKFLOW.md openspec/config.yaml` | advisory/命令表/G2 paths 命中；见 `evidence/architecture/wire-rg.txt` | — |
| S-AdrRef | 是（ADR 形状依赖） | `rg -n Revisit docs/adr/0005-command-style-dispatch-not-graph-runtime.md docs/adr/0006-verify-json-summary.md` | 0005/0006 均含 Revisit；见 `evidence/architecture/adr-rg.txt`（含 Consequences） | — |
| S-BizXProc | N/A | — | — | N/A 理由：无跨进程 HTTP/MQ 业务运行时 seam；量具公共接口由上四行覆盖 |

> 禁止 `python3 -c "print(...)"` 与自指 `verify.py architecture-fitness`。合法兜底：`rg` / `verify.py architecture` / `verify.py commands`（读取仓库并落盘输出）。

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| ADR-0005（Command 式派发） | 是 | 有 | 有 | 证据：`evidence/architecture/adr-rg.txt` |
| ADR-0006（verify json） | 是 | 有 | 有 | 同上 |
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新难回退架构选型 |

## 整表 N/A

- [ ] 本 change 适用整表 N/A  
- **不适用**：存在 QAS / Seam / ADR 触发项（D5）。
