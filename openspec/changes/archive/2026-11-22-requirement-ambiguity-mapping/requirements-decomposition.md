# 需求拆解: requirement-ambiguity-mapping

**需求源模式**: B（本轮指令归档）
**状态**: G0 共同理解成立（用户：按推荐一路到归档）

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 歧义扫描表 | 适用时 ≥4 行 ≥2 类，处置落到 Q/A/接受 | P0 |
| BP2 | 示例映射 | 每 P0 REQ ≥1 可判定 WHEN/THEN | P0 |
| BP3 | 来源枚举与 Agent 推断纪律 | 四值；推断须答或转假设 | P0 |
| BP4 | 问题召回双统计 | 漏问/加戏计数必在 | P0 |
| BP5 | 校验器与接线 | ambiguity-scan 八件套 + 规则层 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注（含 REQ ID） |
|----|---------------------|------------------|--------|----------|----------|--------------------------|
| IX1 | WHEN Phase 0 未知度 medium/high 或风险 high/critical | THEN clarify 必须填 §2′/§2″ | alignment | clarify | 缺节 → ambiguity-scan advisory/strict FAIL | REQ-SCAN |
| IX2 | WHEN 问题卡来源=Agent 推断且未答 | THEN 不得勾 DoR；clarify FAIL | clarify | assumptions | 转 A-id 或用户回答 | REQ-SRC |
| IX3 | WHEN 新子命令接入 | THEN 命令表与 AGENTS advisory 同步 | verify | rules | commands 差集非空则 FAIL | REQ-WIRE |

- [ ] 无跨能力联动 —— （不适用：上表 ≥1）

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| verify.py ambiguity-scan | 校验器 | 主 Agent / CI | advisory |
| verify.py clarify | 校验器 | 主 Agent / CI | fatal 含来源 |

## 4. 业务约束

- 不改上游技能；stdlib；advisory 默认
- 单一权威：分级在 AGENTS，步骤在 WORKFLOW，术语在 glossary

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 旧「用户」来源失效 | 存量 clarify 红 | 同步 order-export 样例 |
| 假绿（缺节非 strict） | 误以为已扫 | selftest soft/strict 对照 |

## 6. Non-Goals

- 不重写 grill-with-docs；不做 Event Storm；不引入外部依赖

## 7. 业务落地映射

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|------------|
| BL1 | Phase 0 能发现双合理解释 | §2′ 表 + ambiguity-scan | AM-R1-1 / AS-SCAN |
| BL2 | 抽象缺口变可判例子 | §2″ + P0 覆盖 | AM-R2-1 / AS-EX |
| BL3 | 漏问/加戏可召回 | §7 双计数 | AM-R4-1 / AS-RECALL |

## 8. 必填澄清维度（Phase 0）

| 维度 | 结论 / 处置 | 证据落点 |
|------|-------------|----------|
| 业务解释歧义（同一现象两种合理解释） | 已扫描：4 类 / 4 行 → Q1,Q2,A1,Q3 | clarify §2′ / §2″ |
