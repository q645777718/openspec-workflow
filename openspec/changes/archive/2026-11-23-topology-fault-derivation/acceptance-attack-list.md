# 验收对抗攻击清单 · topology-fault-derivation

| 攻击 ID | 角色 | 攻击面 | 严重度 | 关闭方式 |
|---------|------|--------|--------|----------|
| A-FD-1 | testing-acceptance-adversary | 七信号全未触发且无理由 | high | 模板+verify 要求未触发: 理由；本 change S1/S4 触发 |
| A-FD-2 | testing-acceptance-adversary | 触发但不写反向 / 结论未抓住 | high | §4″ + B-FD-R3-1 |
| A-FD-3 | testing-acceptance-adversary | flaky 断言蒙混 | high | `_FAULT_FLAKY` + B-FD-R2-1 |
| A-FD-4 | testing-acceptance-adversary | revision 不同步仍宣称 DoD | high | verify revision + B-FD-R4-3 |

制作方 ≠ 对抗方（Maker≠Checker）。
