# 验收样本集：acceptance-coverage-anti-lazy

> 本 change 为规则集改动；样本校验的是**规则接线与产物形状**，不是业务运行时。

| 判据 | 层 | verify | 正常路径 | 边界/异常 |
|------|----|--------|----------|-----------|
| VAC-R1-1 | L1 | `test -f …/equivalence-inventory.md` 形状 | 有表头+行 ID | 无清单文件 → fail |
| VAC-R2-1 | L1 | 专家文件+AGENTS 表含 adversary | slug 在清单 | 缺专家文件 → fail |
| VAC-R3-1 | L1 | 攻击清单模板含 severity/close | 字段齐 | 缺 severity 列 → fail |
| VAC-R4-1 | L1 | 活库模板+勾选段 | 可勾选 | 无勾选段 → fail |
| VAC-R5-1 | L1 | qc-report 有密度行 | 有结论 | 缺行 → advisory fail |

## 等价类/组合清单（自举）

| 行 ID | 维度 | 分区 | 覆盖 |
|-------|------|------|------|
| INV-1 | 产物 | 清单/样本/攻击清单/活库 | AS VAC-R* |
| INV-2 | 角色 | 样本作者 vs 对抗者 | VAC-R2 |
| INV-3 | 严重度 | high 五触发 / low | VAC-R3 |
| INV-4 | 关闭 | 补样本/改上游/推迟 | VAC-R3 |
| INV-5 | 门禁 | fatal vs advisory | VAC-R5 |

## seam × 边界类

本 change 无目标产品 seam；边界类表 **N/A — 规则集改动，适用 `test-quality` 对目标项目；本仓以 VAC 双向样本替代**。

| Seam | 说明 |
|------|------|
| S-* | 全部 N/A + 理由：无运行时实现代码 |

## 可证伪

| 步骤 | 动作 | 预期 |
|------|------|------|
| 种红 | 暂删 AGENTS 中 adversary 行 | delivery-chain/experts 或手工核对失败 |
| 回滚 | 恢复 | 复绿 |
