# 执行契约：architecture-fitness-gates

**Change**: `architecture-fitness-gates`  
**Status**: designed  
**Owner**: `engineering-backend-architect`  
**输入**: proposal.md、design.md、规约、acceptance-samples.md  
**范围权威**: Phase 0 对齐记录  
**Blocked by（change 级）**: —  
**HITL 载荷**: 用户已确认「按推荐一直到归档」  
**角色锁**：Phase 3 禁止静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行：按 blocking edges T00→T01→T02→T03→T04 逐张推进；禁止并行派发。
- **W0 N/A（跨进程）**：无跨 FE·BE/HTTP·MQ；量具走通以 T00–T03 + selftest 为 W0 等价物。
- 闭环门闩：**N/A** — 无跨 seam 业务主路径；跨能力 IX 由 CLI 样本覆盖。

## T00 — 模板

- **Title**: T00 适应度与设计/审查模板
- **What it delivers**: `templates/architecture-fitness.md` 四节；`templates/design.md` §2 高优 QAS=命令+频率（禁人工对照）、§4 Seams 指向适应度证据；`templates/review-report.md` Architecture & Risk 强制引用适应度或 N/A+理由
- **执行者**: `engineering-backend-architect`
- **Blocked by**: —
- **Status**: done
- **attempt**: 2
- **DoD 层**: L2
- **落地文件集**:
  - `templates/architecture-fitness.md`
  - `templates/design.md`
  - `templates/review-report.md`
- **AS refs**: `AF-R5-1`, `G-AF-R5-1`, `B-AF-R5-1`
- **implementation notes**: 节标题与列名须可被校验器稳定解析；勿在规约中写路径
- **Acceptance criteria**:
  - [x] 适应度四节模板存在
  - [x] design §2/§4 纪律成文
  - [x] review Architecture & Risk 引用/N/A 纪律成文

## T01 — check_architecture_fitness

- **Title**: T01 实现适应度检查与难回退 ADR 增强
- **What it delivers**: `check_architecture_fitness`（存在性、命令/频率/证据、Seam CodeGraph|兜底、整表 N/A、ADR 可解析+Consequences/Revisit）；既有 `check_architecture` 增「难回退缺 ADR」advisory/strict；纳入 `ADVISORY_CHECKS` / `--strict`
- **执行者**: `engineering-backend-architect`
- **Blocked by**: T00
- **Status**: done
- **attempt**: 2
- **DoD 层**: L3
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: `AF-R1-1`, `AF-R2-1`, `AF-R3-1`, `G-AF-R1-1`, `B-AF-R1-1`, `G-AF-R2-1`, `B-AF-R2-1`, `G-AF-R3-1`, `B-AF-R3-1`
- **implementation notes**: 仅 stdlib；禁止伪造输出；人工对照关键词须可检出
- **Acceptance criteria**:
  - [x] 子命令 `architecture-fitness` 可运行
  - [x] 非 strict 缺口 ⇒ PASS + ADVISORY
  - [x] `--strict` 缺口 ⇒ FAIL
  - [x] 难回退缺 ADR ⇒ advisory/strict

## T02 — 接线 AGENTS / WORKFLOW / config

- **Title**: T02 规则层与配置接线
- **What it delivers**: 命令表行、Phase 1/2 检查项指向、AGENTS advisory 覆盖 architecture-fitness、config G2 含 `architecture-fitness.md`、G3 含 `evidence/architecture/**`、ALL_CHECKS / BUSINESS_SEGMENT / SUBCOMMANDS 注册
- **执行者**: `engineering-backend-architect`
- **Blocked by**: T01
- **Status**: done
- **attempt**: 2
- **DoD 层**: L2
- **落地文件集**:
  - `WORKFLOW.md`
  - `AGENTS.md`
  - `openspec/config.yaml`
  - `scripts/verify.py`
- **AS refs**: `AF-R4-1`, `G-AF-R4-1`, `B-AF-R4-1`
- **Acceptance criteria**:
  - [x] `verify.py commands` 含 architecture-fitness
  - [x] AGENTS advisory 表列明本检查
  - [x] config G2 paths 含 architecture-fitness.md；G3 含 evidence/architecture/**

## T03 — selftest

- **Title**: T03 量具自证正负样本
- **What it delivers**: selftest 好样本（合规适应度表 PASS）；坏样本：人工对照、Seam 无证据、ADR 缺 Revisit、非法整表 N/A；soft/strict 行为断言
- **执行者**: `engineering-backend-architect`
- **Blocked by**: T02
- **Status**: done
- **attempt**: 2
- **DoD 层**: L3
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: `AF-R1-1`, `AF-R2-1`, `AF-R3-1`, `AF-R4-1`, `AF-R5-1`, `G-AF-R4-1`, `B-AF-R1-1`, `B-AF-R2-1`, `B-AF-R3-1`
- **Acceptance criteria**:
  - [x] `python3 scripts/verify.py selftest` 绿
  - [x] soft/strict 夹具覆盖适应度检查

## T04 — evidence

- **Title**: T04 写入 evidence 与覆盖矩阵
- **What it delivers**: coverage-matrix / probe / architecture 证据目录；verify selftest/all/strict/architecture-fitness 实跑输出（无管道，捕获 verify.py 自身 exit）
- **执行者**: `testing-integration`
- **Blocked by**: T03
- **Status**: done
- **attempt**: 2
- **DoD 层**: L3
- **落地文件集**:
  - `openspec/changes/architecture-fitness-gates/evidence/coverage-matrix.md`
  - `openspec/changes/architecture-fitness-gates/evidence/probe.md`
  - `openspec/changes/architecture-fitness-gates/evidence/architecture/`
  - `openspec/changes/architecture-fitness-gates/evidence/requirement-trace.md`
  - `openspec/changes/architecture-fitness-gates/evidence/verify-selftest.txt`
  - `openspec/changes/architecture-fitness-gates/evidence/verify-runs.txt`
- **AS refs**: `AF-R1-1`, `AF-R2-1`, `AF-R3-1`, `AF-R4-1`, `AF-R5-1`
- **Acceptance criteria**:
  - [x] evidence 含矩阵、probe、architecture 证据
  - [x] verify 实跑 FAIL=0、exit=verify.py

## W0 — Walking Skeleton

- **DoD 层**: L3
- **说明**: **W0 N/A（跨进程骨架）** — 无跨 FE·BE/HTTP·MQ/新基础设施运行时；量具走通以 T00–T03 + `selftest` 为 W0 等价物。

## 闭环门闩

闭环 N/A — 无跨 seam 业务主路径；规则集 + 校验器量具增强。跨能力 IX1–IX5 由 CLI 行为样本覆盖。
