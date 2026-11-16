# 缺口攻击清单: marketing-system-dogfood

**作者角色**: `testing-acceptance-adversary`  
**Maker≠Checker**: 与样本作者分离（同会话 degraded，已声明）

| ID | 描述 | 严重度 | 依据 | 关闭动作 |
|----|------|--------|------|----------|
| A1 | 漏「停用后仍可绑定」反例 | high（对外行为契约） | EQ-1 | 已关闭：B-MCS-R1-1 / B-MCS-R4-1 |
| A2 | 把真发写进完成条件 | high（范围漂移） | EQ-2 / Non-Goals | 已关闭：B-MCS-R2-1 + R5 |
| A3 | 构成深度表漏「触达真发」shallow | low | Q3 / 构成深度 | 已关闭：L8 shallow+upgrade |
| A4 | 误把狗粮 capability 同步进共享规约 | high（规则仓污染） | MCS-R5 | 已关闭：DoD 条 + 归档清单 |

## 构成深度类攻击

| ID | 描述 | 严重度 | 关闭 |
|----|------|--------|------|
| D1 | 身份/立场误标 deep 却无人设产物 | low | L4 已 N/A+理由 |
