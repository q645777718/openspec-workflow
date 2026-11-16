# 验收样本集: cross-capability-interaction-probe

**产出者**: Phase 1（规则集样本）  
**消费方**: Phase 3  
**纪律**: 与 design 同轮；无路径写入规约正文。

| 判据 | 层 | verify | 正常路径 | 边界/异常路径 |
|------|----|--------|----------|----------------|
| IX-R1-1 | L1 | 检索拆解模板：跨能力业务交互、WHEN、THEN、源能力、目标能力、失败策略、无跨能力联动 | 均命中 | 删交互节 → delivery-chain FAIL |
| IX-R1-2 | L1 | 检索 WORKFLOW Phase0 ⑤′ + G0 出口交互形状句；AGENTS fatal 决策句 | 均命中 | 删 ⑤′ → 规程缺口 |
| IX-R2-1 | L1 | 技能目录存在；AGENTS 清单 31/2 本仓；PM 边界含探针 | 一致 | 计数漂移 → skill-count FAIL |
| IX-R3-1 | L2 | `python3 scripts/verify.py delivery-chain` | PASS（含活动 IX） | 空交互表活动拆解 → FAIL |
| IX-R3-2 | L2 | 种红→红→回滚（evidence） | 双侧证据 | 仅单侧不算 |
| IX-R4-1 | L1 | `python3 scripts/verify.py revision`；DoD 副本条 | PASS / 标记对齐 | 标记落后 → FAIL |

## Failure↔AS

| 失败模式 | AS |
|----------|-----|
| 模板缺交互节 | IX-R1-1 |
| 空表放行 | IX-R3-1 / IX-R3-2 |
| 技能计数漂移 | IX-R2-1 |
| 副本死文档 | IX-R4-1 |

## seam × 边界类

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S-DecompShape | 空表无声明 → FAIL | 单能力无联动合法 | 接口行冒充禁止 | 占位 IX 不算 | N/A | 删节 | N/A 文档 | N/A | N/A | N/A |
| S-ProbeSkill | 缺技能 | 条件加载 | 替换 grilling 禁止 | 空 SKILL | N/A | 删目录 | N/A | N/A | N/A | N/A |
| S-VerifyShape | 无活动文件跳过 | 有文件必核 | N/A | 坏理由勾选 | N/A | 种红空表 | 可重入 | N/A | N/A | N/A |

> 清洁上下文 / 耦合链路 / 量级阶梯：**不适用** — 无运行时产品 seam；理由 = 规则集形状门禁。

## 走通骨架 / 闭环

| 字段 | 值 |
|------|-----|
| 门闩 | 模板绿 → 活动 IX 绿 → 种红红 → 回滚绿 → revision 绿 |
| VERIFY | IX-R1-1 + IX-R3-1 + IX-R3-2 + IX-R4-1 |
| 完成层 | L2 |
| 禁止 | vendor 完整 Event Storm；语义正确性假称机械 fatal |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 1 | 去掉活动拆解全部 IX 行且不勾选无联动 | delivery-chain FAIL | IX-R3-2 |
| 2 | 恢复 IX1/IX2 | delivery-chain PASS | IX-R3-1 / IX-R3-2 |

证据：`evidence/falsifiability-delivery-chain-ix.md`
