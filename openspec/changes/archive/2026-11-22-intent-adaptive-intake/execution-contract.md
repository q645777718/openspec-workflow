# 执行契约：intent-adaptive-intake

## T00 — A-T00 脚手架

- **Title**: T00 A-T00 报告字段与 seed 进度脚手架
- **What it delivers**: qc/review 模板「返工模式」「被审产物集」可被 `_field` 解析；selftest 断言种子进度计数为 1；括号说明回归
- **执行者**: engineering-backend-architect
- **Blocked by**: —
- **Status**: done
- **attempt**: 2
- **DoD 层**: L1
- **落地文件集**:
  - `templates/qc-report.md`
  - `templates/review-report.md`
  - `scripts/verify.py`（selftest A-T00 段）
- **AS refs**: `IA-R4-1`, `G-IA-R4-1`, `B-IA-R4-1`
- **implementation notes**: 字段行保持「**返工模式**：」裸字段；可选括号说明另起行或可解析后缀
- **Acceptance criteria**:
  - [x] selftest 打印模板报告字段可解析
  - [x] seed 进度计数为 1
  - [x] 括号说明回归通过

## T01 — 模板

- **Title**: T01 clarify / requirement-trace / AS 映射模板
- **What it delivers**: 需求画像、适用性网格、13 列问题卡、DoR 两项、requirement-trace 模板、acceptance-samples REQ↔AS 节
- **执行者**: engineering-backend-architect
- **Blocked by**: T00
- **Status**: done
- **attempt**: 2
- **DoD 层**: L2
- **落地文件集**:
  - `templates/clarify.md`
  - `templates/requirement-trace.md`
  - `templates/acceptance-samples.md`
- **AS refs**: `IA-R1-1`, `IA-R2-1`, `G-IA-R1-1`
- **Acceptance criteria**:
  - [x] 模板含 §0 需求画像与适用性列
  - [x] DoR 含需求画像已定 / REQ 条目已编号
  - [x] requirement-trace 声明 G2/G3 分落点
  - [x] acceptance-samples 含 REQ ↔ AS 映射节

## T02 — check_intake / check_trace

- **Title**: T02 实现摄入与追溯检查
- **What it delivers**: `check_intake`、`check_trace`、`ADVISORY_CHECKS`、`--strict`、枚举常量与 soft/strict 行为
- **执行者**: engineering-backend-architect
- **Blocked by**: T01
- **Status**: done
- **attempt**: 2
- **DoD 层**: L3
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: `IA-R1-1`, `IA-R2-1`, `IA-R3-1`, `G-IA-R1-1`, `B-IA-R1-1`, `G-IA-R2-1`, `B-IA-R2-1`
- **Acceptance criteria**:
  - [x] `intake`/`trace` 子命令可运行
  - [x] 非 strict 缺口 ⇒ PASS + ADVISORY
  - [x] `--strict` 缺口 ⇒ FAIL
  - [x] G2/G3 列约束与孤儿 AS 检测生效

## T03 — 接线 WORKFLOW / AGENTS / config

- **Title**: T03 规则层与配置接线
- **What it delivers**: 命令表两行、Phase 检查项、AGENTS advisory 覆盖 intake/trace、config G2/G3 含 requirement-trace、ALL_CHECKS/BUSINESS_SEGMENT 注册
- **执行者**: engineering-backend-architect
- **Blocked by**: T02
- **Status**: done
- **attempt**: 2
- **DoD 层**: L2
- **落地文件集**:
  - `WORKFLOW.md`
  - `AGENTS.md`
  - `openspec/config.yaml`
  - `scripts/verify.py`（注册表）
- **AS refs**: `IA-R3-1`, `G-IA-R3-1`, `B-IA-R3-1`
- **Acceptance criteria**:
  - [x] `verify.py commands` 含 intake/trace
  - [x] AGENTS advisory 表列明两类
  - [x] config G2 paths 含 requirement-trace；G3 注释分文件纪律

## T04 — 样例 + selftest

- **Title**: T04 examples 与 selftest 夹具
- **What it delivers**: order-export 等样例对齐；selftest 好样本与 soft/strict intake、trace 坏样本
- **执行者**: engineering-backend-architect
- **Blocked by**: T03
- **Status**: done
- **attempt**: 2
- **DoD 层**: L3
- **落地文件集**:
  - `docs/examples/order-export/**`
  - `scripts/verify.py`（selftest 段）
- **AS refs**: `IA-R5-1`, `IA-R4-1`, `G-IA-R5-1`
- **Acceptance criteria**:
  - [x] 样例含需求画像与 requirement-trace
  - [x] `python3 scripts/verify.py selftest` 绿

## T05 — 证据

- **Title**: T05 写入 evidence 与覆盖矩阵
- **What it delivers**: probe / coverage-matrix / G3 requirement-trace / verify 实跑输出（无管道，捕获 verify.py 自身 exit）
- **执行者**: testing-integration
- **Blocked by**: T04
- **Status**: done
- **attempt**: 2
- **DoD 层**: L3
- **落地文件集**:
  - `openspec/changes/intent-adaptive-intake/evidence/**`
- **AS refs**: `IA-R1-1`, `IA-R2-1`, `IA-R3-1`, `IA-R4-1`, `IA-R5-1`
- **Acceptance criteria**:
  - [x] evidence 含 coverage-matrix、probe、requirement-trace
  - [x] verify-selftest / verify-runs 含真实命令输出且 FAIL=0、exit=verify.py

## W0 — Walking Skeleton

- **DoD 层**: L3

合规 clarify + 双相位 trace → `intake`/`trace` → `selftest`（含 A-T00）。

## 闭环门闩

闭环 N/A — 无跨 seam 业务主路径；规则集 + 校验器量具增强。跨能力 IX 由 CLI 行为样本覆盖。
