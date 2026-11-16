# 缺口攻击清单: audit-pass-inbox-notify

**角色**: testing-acceptance-adversary（文档轮自检）  
**isolation**: degraded

| ID | 攻击 | 严重度 | 关闭 |
|----|------|--------|------|
| A1 | 通过了但从不发信 | high | B-APN-R1-1 种红 + IX1 |
| A2 | 发信失败把通过改掉 | high | R2 + B-APN-R2-1 |
| A3 | 重放刷屏 | high | R3 + 幂等样本 |
| A4 | 通知到错误用户 | high | 契约必填 applicantId；实现轮加错人样本 |
| A5 | 把驳回也塞进本 change | low | Non-Goals；未分级关闭=已排除 |

A4 关闭：规约已要求收件人=申请人；**可执行错人样本推迟到目标仓实现轮**（触发条件=开 T01）。
