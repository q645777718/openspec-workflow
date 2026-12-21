# Design: HITL 硬门禁

## 1. 组件与数据流

```text
[.flow/decision-gate.json]  ─┐
[.decisions/*.json 记录]     ─┼→ DecisionGate.evaluate(phase, ...)
[decision-matrix phase_requirements] ─┘        │
                                               ▼
                                        Verdict(ok, missing, pending, invalid, mode)
                                               │
       ┌───────────────────┬───────────────────┼──────────────────┐
       ▼                   ▼                   ▼                  ▼
  osw state advance    osw ship          verify.py decision   flow_gate（已有）
       │                   │                   │
       └─ StateError ◀─────┴─ ShipError ◀─────┴─ FAIL
```

单向依赖：所有执法点都调用同一个 `DecisionGate.evaluate`，不各自实现判定（单一所有权）。

## 2. 核心语义：fail closed

| 场景 | 今天 | 改后 |
|------|------|------|
| 无配置文件（`unconfigured`） | `ok=True` 放行 | **`ok=False`**，`missing` = 该阶段全部必需类型 |
| 已配置、缺必需决策 | `ok=False` | `ok=False`（不变） |
| 已配置、全部获批 | `ok=True` | `ok=True`（不变） |

关键实现：`evaluate(require_all_phase=True)` 成为**默认**。原默认 `False` 导致
`phase_requirements` 只有显式 `--all-phase` 才生效——这是「未配置即放行」的根因。

## 3. 三个执法点

### 3.1 `osw state advance`

推进到 Phase N 前：

```python
verdict = DecisionGate(change).evaluate(phase=N)
if not verdict.ok:
    raise StateError(f"缺 Phase {N} 必需决策：{', '.join(verdict.missing)}\n"
                     f"  补救：decision_ctl init --change-dir {change} --host <host> --all-phase")
```

`--force` **不**跳过决策门禁（否则等于没有门禁）；只跳过阶段序检查。

### 3.2 `osw ship`

发布前额外要求：

```python
verdict = DecisionGate(change).evaluate(phase="5")
if not verdict.ok:
    raise ShipError(...)
```

理由：`release_irreversible` 是 L3，Phase 5 必需类型。

### 3.3 `verify.py decision`

`report.add("decision", FAIL if problems else PASS, ...)`——把 `ADVISORY:` 前缀去掉。
归档 change（`.openspec.yaml` 的 `status: archived`）豁免，理由：冻结历史由基线哈希守护。

## 4. `osw new` 自动初始化

`osw new` 末尾调用 `decision_ctl init`，使新 change 一开始就是 `mode: configured`。
这样「未配置」只存在于**本次改动之前**的既有 change 与手工构造的破损状态。

## 5. 防伪造

决策记录是 JSON，agent 能造。防线：

| 手段 | 拦什么 |
|------|--------|
| `input_hash` 绑定被审产物 | 改了产物但没重新裁决 ⇒ stale |
| `gate_hash` | 改了门禁配置但没重新裁决 |
| 载荷枚举校验（4 种） | 自造 `status: APPROVED` 但无载荷 ⇒ invalid |
| 阶段必需类型 | 漏记某类决策 ⇒ missing |

**明确边界**：以上只能证明「有记录且未被篡改」，**不能**证明「用户真的说过」。
后者只能靠宿主 UI 证据，代码里如实标注 `NOT_EVALUATED`，不冒充。

## 6. 候选方案与取舍

| 候选 | 裁决 | 决策因素 | 可逆性 | 否决理由 | 改选触发 |
|------|------|----------|--------|----------|----------|
| A fail-closed（未配置即阻断） | **采纳** | 门禁不可绕过；与 `flow_gate` 既有语义一致 | 高：回退 `require_all_phase` 默认值 | — | 若迁移成本不可接受再议 |
| B 保持 unconfigured 放行 | 否决 | 向后兼容好 | 高 | 用户明确拒绝；等于门禁不存在 | — |
| C 默认关闭 + opt-in 配置 | 否决 | 迁移平滑 | 高 | 与「强制门禁」直接冲突 | — |
| D `--force` 可跳过决策门禁 | 否决 | 运维方便 | — | 等于给 agent 一把万能钥匙 | — |

## 7. 机制如何支撑业务落地

| 业务结果 | 方案机制 | 可证伪验收 |
|----------|----------|------------|
| 缺决策推不动 | `advance` 前置 `evaluate` | D2 / D3 |
| 缺决策发不了版 | `ship` 前置 `evaluate` | D5 |
| 门禁不再 advisory | `check_decisions` 升 FAIL | D7 |
| 新 change 一开始就配置 | `osw new` 自动 init | D9 |
| 归档历史不被误伤 | `status: archived` 豁免 | D8 |

## 8. 质量属性 / QAS

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 不可绕过 | 未配置决策门禁的 change 试图推进 | 拒绝并给出补救命令 | 退出码非 0 且 stderr 含 `decision_ctl init` | `advance` 前置 evaluate | `pytest -q tests/test_hitl_hard_gate.py -k advance_blocks_unconfigured` |
| QAS-2 不误伤 | 决策全部获批 | 正常推进/发布 | 退出码 0 | 同一 evaluate 放行 | `-k advance_passes_when_approved` |
| QAS-3 可诊断 | 缺某类决策 | 点名类型 | stderr 含决策类型名 | `verdict.missing` 直出 | `-k advance_blocks_missing` |
| QAS-4 防篡改 | 改记录不改哈希 | 判 invalid | `verdict.invalid` 非空 | `input_hash`/`gate_hash` 绑定 | `-k tampered_blocks` |
| QAS-5 历史豁免 | 归档 change | 不因决策门禁变红 | 该 change 不计入 FAIL | `status: archived` 判断 | `-k archived_exempt` |

## 9. 非目标

- 不实现宿主弹窗；只消费已有 `DecisionStore` 记录。
- 不代用户记录 `APPROVED`。
- 不改 `flow_gate` 既有行为（它已 fail closed，本 change 只补 `osw` 侧与 `verify` 侧）。
