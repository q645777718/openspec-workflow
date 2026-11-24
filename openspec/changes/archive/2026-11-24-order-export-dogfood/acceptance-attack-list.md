# 验收对抗攻击清单 · order-export-dogfood

| 攻击 ID | 角色 | 攻击面 | 严重度 | 关闭方式 |
|---------|------|--------|--------|----------|
| A-OE-1 | testing-acceptance-adversary | 只测快乐路径，PII/跨租户/公式注入不测 | high | B-OE-PII / B-OE-FILTER / B-OE-ENC |
| A-OE-2 | testing-acceptance-adversary | 超限静默截断冒充成功 | high | B-OE-CAP 断言 413 |
| A-OE-3 | testing-acceptance-adversary | 旧状态覆盖新状态 | high | 定向变异 T-STALE 变红 |
| A-OE-4 | testing-acceptance-adversary | 审计写入 PII 正文 | medium | B-OE-AUDIT 断言无手机号 |
| A-OE-5 | testing-acceptance-adversary | 只跑单侧样本就宣称覆盖 | medium | 双向样本表 + 19 个测试 |

制作方 ≠ 对抗方（Maker≠Checker）。
