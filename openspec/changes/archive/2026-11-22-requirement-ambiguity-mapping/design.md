# Design: requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`

## 0. 分步（S1–S5）

S1 范围=指令 A 十落点；S2 量具=ambiguity-scan + clarify 扩展；S3 模板先行；S4 接线；S5 本 change 自证。

## 1. Architecture Overview

在既有澄清工作纸上增三节（歧义扫描 / 示例映射 / 问题召回），校验器解析 markdown 表做形状核对；不新增运行时服务。

## 2. 质量属性 / QAS

| ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|----|------|------|------|------|---------------|
| QAS-1 | 删 §2′ | strict FAIL | 检查结论 | ambiguity-scan | `python3 scripts/verify.py ambiguity-scan --strict --change requirement-ambiguity-mapping` |
| QAS-2 | 来源=猜测 | clarify FAIL | 检查结论 | clarify 来源枚举 | `python3 scripts/verify.py clarify --change requirement-ambiguity-mapping` |
| QAS-3 | §7 缺加戏 | strict FAIL | 检查结论 | 召回双统计 | `python3 scripts/verify.py ambiguity-scan --strict --change requirement-ambiguity-mapping` |
| QAS-4 | 命令表缺子命令 | commands FAIL | 差集空 | commands | `python3 scripts/verify.py commands` |
| QAS-5 | selftest 负样本 | 抓住 | selftest 输出 | selftest | `python3 scripts/verify.py selftest` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A 模板+校验器 | 可复跑 | 与既有量具一致 | 维护表解析 | 高 | 采纳 | selftest 无法表达语义 |
| B 仅文档纪律 | 轻 | 无代码 | 不可复跑 | 高 | 否决 | — |

## 3′. 机制如何支撑（业务落地支撑）

BL1–BL3 由 §2′/§2″/§7 + ambiguity-scan/clarify 支撑；见 requirements-decomposition §7。

## 4. Seams

| Seam | 说明 | 影响 |
|------|------|------|
| clarify↔verify | 表形状 | 缺节/越域被抓 |
| rules↔commands | 判据可达 | commands 双向差集 |

## 10. Walking Skeleton

W0 N/A — 无跨进程/新基础设施；量具自证覆盖可行性。

## 落地顺序

T00 模板与样例 → T01 ambiguity-scan + clarify 扩展 → T02 规则接线 → T03 本 change 产物与证据 → T04 selftest/commands 收口
