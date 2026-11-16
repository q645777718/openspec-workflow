# PRD 输入（需求源模式 B · 本会话归档）

**Change**: `marketing-system-dogfood`  
**性质**: **狗粮** —— 在 `openspec-workflow` 规则仓内走完整流水线，验证构成深度表与门禁真正被执行；**不是**交付真实营销 SaaS。

## 问题陈述

用户要验证 `implementation-depth-adjudication` 落地后，新 change 在有 design 时是否强制构成深度裁决，并能一路产出可归档产物。

## 假装的产品表面（Phase 0 已拍板）

创建/停用活动 + 抽象渠道绑定（不真发）+ 效果摘要；构成深度按 Q3；术语不入根 CONTEXT。

## 成功证明

- 活动 change 含合格 `constituent-depth.md`
- `python3 scripts/verify.py constituent-depth` / 相关门禁可复跑
- 归档后规则仓无残留业务实现义务
