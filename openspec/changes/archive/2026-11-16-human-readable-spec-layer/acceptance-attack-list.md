# 缺口攻击清单: human-readable-spec-layer

**角色**: `testing-acceptance-adversary`（与样本作者分离）  
**isolation**: degraded（同会话；用户授权一路归档）

| ID | 攻击 | 严重度 | 关闭 |
|----|------|--------|------|
| A1 | brief 写成长文墙 | low | 模板短节 + 空占位 FAIL；文笔 advisory |
| A2 | 用 brief 写新行为绕过 spec | high | 纪律：冲突以规约为准；QC 语义对抗 |
| A3 | 旧归档被误要求补 brief | low | Non-Goals：不追溯；verify 只扫活动 change |
| A4 | 文笔主观分挡 G2 | high | R3：文笔仅 advisory |
| A5 | 不产 brief 只改模板 | high | R1 + verify 对有 design 的活动 change 强制 |

全部已分级；高严重度均已关闭（纪律或样本）。
