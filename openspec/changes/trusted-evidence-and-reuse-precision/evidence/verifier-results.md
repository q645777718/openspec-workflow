# 可复跑校验器结果（trusted-evidence-and-reuse-precision）

**Date**: 2026-12-01
**Scope**: 本 change 的规约/证据/台账形状与业务门禁。

## 1. 分项（全部 PASS）

| 命令 | 结果 |
|------|------|
| `python3 scripts/verify.py specs --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py clarify --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py assumptions --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py constituent-depth --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py business-landing --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py human-brief --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py acceptance-coverage` | PASS |
| `python3 scripts/verify.py coverage --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py trace --change trusted-evidence-and-reuse-precision` | PASS（含 `--strict`） |
| `python3 scripts/verify.py guard --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py selection --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py test-evidence --strict` | PASS |
| `python3 scripts/verify.py workpad --change trusted-evidence-and-reuse-precision` | FAIL（G2/G3 drift：本轮更新 `human-brief.md` 与 `evidence/**`；未伪写新 baseline） |
| `python3 scripts/verify.py reports --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py index-freshness` | PASS（CodeGraph 1.6.4，fingerprint 以最新 `flow_gate start` 输出为准） |

## 2. 聚合结果（如实记录，不写 PASS）

命令：

```
OPENSPEC_REQUIREMENT_HMAC_KEY_FILE=.flow/req-hmac.key \
  python3 scripts/verify.py all
```

实际输出摘要：

```
❌ workpad: FAIL
   G2 复算哈希不一致 —— 台账 1cdd2cff891c ≠ 复算 c2c563803964 ⇒ drift
   G3 复算哈希不一致 —— 台账 32aa7904f1e2 ≠ 复算 1ded5e43293b ⇒ drift
❌ requirement-ledger: FAIL
PASS=41 FAIL=2 SKIP=2
「OpenSpec 产物齐全」: pass
「业务门禁通过」: pass
EXIT=1
```

- **FAIL 1 = `workpad`（drift）**：本轮为闭环 18 项 errors 更新了 G2 被审集内的 `human-brief.md` 与 G3 被审集内的 `evidence/**`，旧 baseline 按 drift 规则失效。**未**把旧 hash 改写为新值；归档前需重过 G2、G3，并对 `scripts/wf/sandbox.py` 与新增测试重过 G4。
- **FAIL 2 = `requirement-ledger`**：本 change opt-in `requirement_hardening: true`，但没有真实人类 `requirement_scope` 批准。验收期间用 harness 生成的批准已**删除**，不冒充真实审批。
- 这不是代码缺陷，而是流程前置条件；详见 `evidence/requirement-ledger-status.md`。
- `verify.py all` 退出码为 **1**，因此**不得**表述为“全部校验通过”；本 change 的代码/测试/反向样本验收不受影响。

## 3. 与三缺陷验收的关系

三缺陷的验收判据是：

1. 三个原始反向样本全部被拒（`evidence/reverse-samples.txt`，6/6 OK）；
2. 合法正向样本全部通过（`evidence/positive-samples.txt`，6/6 OK）；
3. 定向测试 111/111 OK；全量回归 539 tests / 533 pass / 0 errors / 1 既存环境失败 / 5 skipped（`CI=1` 复跑同结果）。

以上均已实际执行并记录；`requirement-ledger` 的 NE 不改变这些结论。
