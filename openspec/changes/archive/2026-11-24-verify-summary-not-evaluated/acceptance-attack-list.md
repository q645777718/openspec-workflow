# 验收对抗攻击清单 · verify-summary-not-evaluated

| 攻击 ID | 角色 | 攻击面 | 严重度 | 关闭方式 |
|---------|------|--------|--------|----------|
| A-VS-1 | testing-acceptance-adversary | 只测有 PASS 的组，不测空组 | high | G-VS-NEV / B-VS-NEV 双向样本 |
| A-VS-2 | testing-acceptance-adversary | 用「全 SKIP」冒充「已评估」 | high | T-NEV-01 断言 NOT EVALUATED |
| A-VS-3 | testing-acceptance-adversary | FAIL 与未评估并存时只报未评估 | high | T-EXIT-01 断言退出 1 |
| A-VS-4 | testing-acceptance-adversary | 文本与 JSON 各自算退出码 | medium | T-JSON-01 对齐断言 |
| A-VS-5 | testing-acceptance-adversary | 为让干净态变 2 而改坏 per-check | high | T-GUARD-01 + 既有 selftest 全绿 |
| A-VS-6 | testing-acceptance-adversary | 只在本地有活动 change 时跑一次就宣称通过 | medium | 干净态与活动态两份证据 |

制作方 ≠ 对抗方（Maker≠Checker）。
