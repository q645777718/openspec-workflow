# Architecture Fitness: hitl-hard-gate

**Change**: `hitl-hard-gate`
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。
**分级**: 默认 advisory；`verify.py architecture-fitness --strict` 升 FAIL。

> 高优先级 QAS 的 fitness **必须**是「命令 + 阈值/断言」；禁止「人工对照 / 人工检查」冒充。

## 1. 架构约束

| 约束 ID | 约束 | 来源 | 命令 | 频率 |
|---------|------|------|------|------|
| C1 | 未初始化决策门禁不得放行 | design §3 | `` `pytest -q tests/test_hitl_hard_gate.py -k unconfigured_blocks` `` | 每次改动 `osw_state.py` |
| C2 | `--force` 不得跳过决策门禁 | design §3 | `` `pytest -q tests/test_hitl_hard_gate.py -k force_does_not_bypass_decisions` `` | 每次改动 `osw_state.py` |
| C3 | 发布前判定必须在写入之前 | design §3 | `` `pytest -q tests/test_hitl_hard_gate.py -k ship_blocks_missing` `` | 每次改动 `osw_ship.py` |
| C4 | 既有测试不回归 | execution-contract | `` `.venv/bin/python -m pytest -q tests/` `` | 每次提交前 |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 不可绕过 | `` `pytest -q tests/test_hitl_hard_gate.py -k unconfigured_blocks` `` | 每次改动门禁；断言退出码非 0 且含补救命令 | design §2 QAS-1 |
| QAS-2 不误伤 | `` `pytest -q tests/test_hitl_hard_gate.py -k advance_passes_when_approved` `` | 每次改动门禁；断言获批后退出码 0 | design §2 QAS-2 |
| QAS-3 可诊断 | `` `pytest -q tests/test_hitl_hard_gate.py -k advance_blocks_missing` `` | 每次改动错误文案；断言含缺失类型名 | design §2 QAS-3 |
| QAS-4 防篡改 | `` `pytest -q tests/test_hitl_hard_gate.py -k tampered_blocks` `` | 每次改动存储层；断言篡改后抛 StateError | design §2 QAS-4 |
| QAS-5 历史豁免 | `` `pytest -q tests/test_hitl_hard_gate.py -k archived_exempt` `` | 每次改动 verify；断言归档 change 判 PASS | design §2 QAS-5 |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 require_decisions_ok | 是 | `` `rg -n "def require_decisions_ok" scripts/` `` | 1 处定义，被 4 个命令入口调用 | — |
| S2 阶段键归一化 | 是 | `` `rg -n "phase_key" scripts/osw_state.py` `` | 1 处归一化 | — |
| S3 ship 判定顺序 | 是 | `` `rg -n "require_decisions_ok" scripts/osw_ship.py` `` | 位于 ship() 首部 | — |
| S4 verify decision | 是 | `` `rg -n "ADVISORY_CHECKS" scripts/verify.py` `` | `decision` 已不在集合内 | — |

> **外查触发依据** → `selection-matrix` §0 ③（不在此复制选型正文）。

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| — | N/A | — | — | 本 change 未新增 ADR 文件；决策记录见 design §5 |

## 整表 N/A

- [ ] 本 change 适用整表 N/A
- **理由**：不适用——有 5 条高优 QAS 与 4 个 Seam
- **触发条件**：—
