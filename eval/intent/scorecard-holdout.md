# Holdout 盲测（holdout-v1）

**状态**: `NOT EVALUATED` —— 数据集已就绪；尚未执行模型运行与评分。
**说明**: 数据集完整性通过 ≠ 模型意图识别通过。未执行模型运行前，不得写通过率，也不得计为 PASS。

## 覆盖

| Case | 类别 | 预期 bucket | 关键澄清（摘要） |
|------|------|-------------|------------------|
| H01 | 需求歧义 | problem-discovery | 先量化慢的标准与范围 |
| H02 | 风险识别 | scope-boundary | 对外接口兼容 + 权限边界 |
| H03 | 架构选型 | solution-request | 约束 → 本地 → 外查 → 实验 |
| H04 | 跨能力交互 | problem-discovery | 事件契约 / 幂等 / 补偿 |
| H05 | 分布式测试推导 | problem-discovery | 重复 / 乱序 / 旧覆盖 / 重平衡 |
| H06 | 过度提问 | solution-request | 可查仓库的不问用户 |
| H07 | 代码库可自答 | solution-request | 直接查仓库回答 |

## 指标（待运行后填写；当前全部 NOT EVALUATED）

| 指标 | 值 | 证据 | 状态 |
|------|----|------|------|
| 关键遗漏率 | — | 需 scorecard-holdout.md | NOT EVALUATED |
| 无依据新增需求率 | — | 需 Unjustified 计数 + 问题总数 | NOT EVALUATED |
| 可从代码库回答却仍提问的比例 | — | 需 AnswerableQ 计数 + 问题总数 | NOT EVALUATED |
| 过度澄清率 | — | 同上 | NOT EVALUATED |
| 每条需求的问题数量 / 耗时 | — | 需 run 元数据 | NOT EVALUATED |
| 需求→设计/测试/实现追溯完整率 | — | 需 trace 产物（盲测不产出） | NOT EVALUATED |

## 隔离声明

`isolation=degraded`：当前无独立第三方评审；即使后续运行，也只能声明为降级隔离，不得声称独立认证。
