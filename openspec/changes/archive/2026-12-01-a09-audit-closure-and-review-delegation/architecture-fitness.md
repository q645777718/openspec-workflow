# Architecture Fitness: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Owner**: `engineering-software-architect`

## 1. 结构影响面（Seam）

本 change 触及 **decision 层 ↔ 校验层 ↔ 模板/测试** 四个 seam：

| Seam | 模块 | 关系 |
|------|------|------|
| S1 decision_ctl ↔ wf.decision.* | `scripts/decision_ctl.py` → `scripts/wf/decision/{store,model,broker}` | 单向依赖：CLI 调 store/broker；store 不反依赖 CLI |
| S2 verify.py archive ↔ 归档产物 | `scripts/verify.py` → `openspec/changes/archive/*` | 只读读取 workpad/契约/产物；不写归档 |
| S3 identity_verifier ↔ decision identity | `eval/intent/runner/identity_verifier.py` | 独立判定 reviewer≠runner；不 import decision 层 |
| S4 模板 ↔ 报告产出 | `templates/{decision-matrix,qc-report,review-report}` | 纯数据模板；无代码依赖 |

## 2. 依赖方向与环检测

```
decision_ctl.py ──> wf/decision/{store,model,broker} ──> wf/errors
verify.py (archive) ──> risk_profile (parse_gates) ──> verify.py:aggregate
identity_verifier.py   (独立，无 decision import)
templates/*            (无代码依赖)
```

- 无反向依赖（wf.decision 不 import decision_ctl/verify），**无环**。
- 新增 `challenge` 字段由 model→store→broker 单向流动，未引入跨层回调。

## 3. 影响面证据（可复跑）

```text
$ git show --stat ceccd63 -- scripts templates tests eval | grep -E 'scripts/|templates/|tests/|eval/'
eval/intent/runner/identity_verifier.py |  2 +-
scripts/decision_ctl.py                 | 81 +
scripts/verify.py                       | 62 +
scripts/wf/decision/broker.py           |  1 +
scripts/wf/decision/model.py            |  2 +
scripts/wf/decision/store.py            |  9 +
templates/decision-matrix.json          | 25 +
templates/qc-report.md                  |  5 +
templates/review-report.md              |  5 +
tests/test_flow_integration.py          |  7 +
tests/test_identity_verifier.py         | 20 +
tests/test_unified_decision.py          | 22 +
```

- 解释：改动集中在 decision 域的 store/model/broker 与两个 CLI 校验入口；`identity_verifier` 为一行判定收紧；模板为报告形状补充；测试三个文件覆盖新行为。跨 seam 但每个 seam 改动小、方向单一。

## 4. ADR 一致性

- 与既有「决策证据链 + 身份验证」方向一致（decision store 签名/挑战/L3 hash 绑定为既有约束，本 change 只补强，不放松）。
- 与「单一状态源 = workpad」一致：archive 校验只读，不引入第二状态源。

## 5. 结论

- 结构适配：跨 4 seam 但均为单向小改、无环、无旁路；`identity_verifier` 修复消除一处误判。
- 风险点：challenge 绑定收紧后，未迁移旧 store 可能在 `verify()` 报 problem（属应迁移项，见 data-migration-plan.md）。
