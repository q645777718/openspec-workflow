# Acceptance Attack List: a09-audit-closure-and-review-delegation

**产出者**: testing-acceptance-adversary（Maker≠Checker，独立于样本作者）

| 攻击 ID | 描述 | 严重度 | AS 落点 | 关闭动作 | 关闭证据 | 状态 |
|---------|------|--------|---------|----------|----------|------|
| ATK-1 | 用静态 claims 冒充身份 | high | A09-1 / T-A09-IDENTITY | identity verifier 判定 reviewer==runner 拒绝 | `tests.test_identity_verifier` Ran 12 OK | closed |
| ATK-2 | 改旧归档 evidence 冒充对账 | high | A09-5 | 旧归档产物按 G3/G5 基准复算；篡改使 baseline 漂移即 FAIL | `verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision` → PASS（G3/G5 一致）；负样本 `B-A09-5` 篡改→FAIL；overlay `a09-supersession.json`（HISTORICAL 标注，workpad 不入复算集） | closed |
| ATK-3 | delegated 报告缺 decision 字段 | high | A09-4 | `verify.py reports` 拒绝缺字段 | `verify.py reports` PASS；`evidence/a09-final-independent-review.md` | closed |
| ATK-4 | 归档哈希被改写 | high | A09-3 | `verify.py archive` baseline 不符 FAIL | `tests.test_flow_integration` Ran 20 OK；`verify.py archive` PASS | closed |

## 对抗 → AS 落点完整性

- 每条攻击均有 AS 落点（A09-1/3/4/5）与可复跑关闭证据；无「无落点」攻击项。
- 严重度分级：全部 high（涉及身份/证据链/归档完整性），均已关闭。
