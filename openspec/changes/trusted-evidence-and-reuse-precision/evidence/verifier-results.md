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
| `python3 scripts/verify.py workpad --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py reports --change trusted-evidence-and-reuse-precision` | PASS |
| `python3 scripts/verify.py index-freshness` | PASS（CodeGraph 1.6.4，fingerprint 197d6d182398） |

## 2. 聚合结果（如实记录，不写 PASS）

命令：

```
OPENSPEC_REQUIREMENT_HMAC_KEY_FILE=.flow/req-hmac.key \
  python3 scripts/verify.py all
```

实际输出摘要：

```
❌ requirement-ledger: FAIL
PASS=42 FAIL=1 SKIP=2
「OpenSpec 产物齐全」: pass
「业务门禁通过」: pass
EXIT=1
```

- **唯一 FAIL = `requirement-ledger`**：本 change opt-in `requirement_hardening: true`，但没有真实人类 `requirement_scope` 批准。验收期间用 harness 生成的批准已**删除**，不冒充真实审批。
- 这不是代码缺陷，而是流程前置条件；详见 `evidence/requirement-ledger-status.md`。
- `verify.py all` 退出码为 **1**，因此**不得**表述为“全部校验通过”；本 change 的代码/测试/反向样本验收不受影响。

## 3. 与三缺陷验收的关系

三缺陷的验收判据是：

1. 三个原始反向样本全部被拒（`evidence/reverse-samples.txt`，6/6 OK）；
2. 合法正向样本全部通过（`evidence/positive-samples.txt`，6/6 OK）；
3. 定向测试 110/110 OK；全量回归 525 tests / 519 pass / 1 既存环境失败 / 5 skipped。

以上均已实际执行并记录；`requirement-ledger` 的 NE 不改变这些结论。
