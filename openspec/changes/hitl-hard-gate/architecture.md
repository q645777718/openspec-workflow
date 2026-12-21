# 架构: hitl-hard-gate

## 1. 组件与数据流

```text
[.flow/decision-gate.json] ─┐
[.decisions/*.json 记录]    ─┼→ DecisionGate.evaluate(phase=…)  → Verdict
[decision-matrix 阶段要求]  ─┘        │
                                      ▼
                       osw_state.require_decisions_ok(change, phase)
                                      │
        ┌──────────────┬──────────────┼──────────────┬──────────────┐
        ▼              ▼              ▼              ▼              ▼
  osw state       osw run collect  osw run auto    osw ship     verify.py decision
  advance         (S4)             (S4)            (S6 之前)     (FAIL)
```

单向依赖：三个执法点都调用同一个 `require_decisions_ok` / `DecisionGate.evaluate`，
不各自实现判定（单一所有权）。`evaluate` 保持纯查询，fail-closed 只在执法点。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 不可绕过 | 未初始化决策门禁的 change 试图推进 | 拒绝并给出补救命令 | 退出码非 0 且含 `decision_ctl init` | `advance` 前置 `require_decisions_ok` | `pytest -q tests/test_hitl_hard_gate.py -k unconfigured_blocks` |
| QAS-2 不误伤 | 决策全部获批 | 正常推进/发布 | 退出码 0 | 同一 evaluate 放行 | `pytest -q tests/test_hitl_hard_gate.py -k advance_passes_when_approved` |
| QAS-3 可诊断 | 缺某类决策 | 点名类型 | stderr 含决策类型名 | `verdict.missing` 直出 | `pytest -q tests/test_hitl_hard_gate.py -k advance_blocks_missing` |
| QAS-4 防篡改 | 改记录不改哈希 | 判损坏并阻断 | `StoreCorrupt` → `StateError` | `record_sha256` 校验 | `pytest -q tests/test_hitl_hard_gate.py -k tampered_blocks` |
| QAS-5 历史豁免 | 归档 change | 不因决策门禁变红 | 该 change 不计入 FAIL | `status: archived` 判断 | `pytest -q tests/test_hitl_hard_gate.py -k archived_exempt` |

## 3. 候选方案与取舍

| 候选 | 裁决 | 决策因素 | 可逆性 | 否决理由 | 改选触发 |
|------|------|----------|--------|----------|----------|
| A fail-closed（未配置即阻断） | **采纳** | 门禁不可绕过；与 flow_gate 既有语义一致 | 高：回退 `evaluate` 行为与三个执法点 | — | 迁移成本不可接受时再议 |
| B 保持 unconfigured 放行 | 否决 | 向后兼容好 | 高 | 用户明确拒绝；等于门禁不存在 | — |
| C 默认关闭 + opt-in 配置 | 否决 | 迁移平滑 | 高 | 与「强制门禁」直接冲突 | — |
| D `--force` 可跳过决策门禁 | 否决 | 运维方便 | — | 等于给 agent 一把万能钥匙 | — |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据 | 下游实现票 |
|------|------|----------------|----------|------------|-----------|
| S1 | `require_decisions_ok` | 输入 change + phase，输出 None 或抛 `StateError` | 无阻断能力 | §2 QAS-1 | T01 |
| S2 | 阶段键归一化 | `S0`→`0`；否则矩阵查不到需求 | 门禁静默失效 | §2 QAS-1 | T01 |
| S3 | `ship` 判定顺序 | 门禁先于任何写入 | 被拒仍留 MANIFEST | §2 QAS-2 | T03 |
| S4 | `verify.py decision` | 移出 advisory 集合 | 门禁重新变软 | §2 QAS-1 | T04 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 fail closed | 阻断 / 放行 | 阻断 | 用户明确要求 | — |
| D2 判定只在命令入口 | 入口 / 库层 | 入口 | 夹具与迁移不被误伤 | — |
| D3 `--force` 不跳决策 | 跳过 / 不跳 | 不跳 | 否则无门禁 | — |
| D4 发布前判定先于写入 | 之前 / 之后 | 之前 | 被拒不留半成品 | — |
