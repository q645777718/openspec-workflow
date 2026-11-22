# 验收样本集: sdd-spec-acceleration

**产出者**: Phase 1  **消费方**: Phase 3
**纪律**: 与 design 同轮；本文件为规则集变更的样本。

| 判据 | 层 | verify | 正常路径 | 边界/异常路径 |
|------|----|--------|----------|----------------|
| SA-R1-1 | L1 | `grep -n "填写顺序\|stale" templates/design.md` | 命中 §0 | 删 §0 → 无命中 |
| SA-R2-1 | L1 | `grep -n "需求对抗" WORKFLOW.md` | 命中出口节 | 删段 → 无命中 |
| SA-R3-1 | L1 | `grep -n "ACCEPT_WITH_RISKS\|APPROVED\|REVISE\|BLOCKED" WORKFLOW.md` | 四类均命中 | 缺一类 → 失败 |
| SA-R4-1 | L1 | `test -f templates/qc-report.md && grep -n "isolation\|过度设计" templates/qc-report.md` | 文件存在且命中 | 缺文件 → 失败 |
| SA-R5-1 | L1 | `grep -n "主路径逻辑流\|设计期探针" templates/design.md` | 两节命中 | 删节 → 失败 |
| SA-R6-1 | L1 | `grep -n "Scratch\|角色锁" WORKFLOW.md AGENTS.md` | 两机制命中 | 删句 → 失败 |
| SA-R7-1 | L1 | `grep -n "AS refs\|Failure" templates/execution-contract.md templates/acceptance-samples.md` | 两处命中 | 缺字段 → 失败 |
| SA-R8-1 | L1 | `grep -n "自愈门禁环\|resume" AGENTS.md WORKFLOW.md` | 命中 | 无命中 → 失败 |
| SA-R9-1 | L3 | 见闭环：三处副本 grep | 权威源+Cursor+ZCode 均含「填写顺序」 | 仅权威源有 → L3 失败 |

## Failure↔AS

| 失败模式 | AS |
|----------|-----|
| 模板缺 §0 | SA-R1-1 异常 |
| qc-report 缺失 | SA-R4-1 异常 |
| 同步漏 Cursor | SA-R9-1 异常 |

## seam × 边界类

> 每个 design seam 七类：覆盖写 AS-id，或 `N/A` + 理由。覆盖数 + 已声明不适用数 = 7。

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 |
|------|----------|--------|------------|------------|------------|----------|------------|
| S-tmpl | SA-R1-1 | N/A — 静态文档模板无数值边界 | N/A — 无配额/限长语义 | N/A — 无解析器输入面 | N/A — 无消息序 | SA-R4-1 | N/A — 单写者模板无并发写 |
| S-rule | SA-R2-1 | N/A — 规程条文无数值边界 | N/A — 无限流语义 | N/A — 无协议解析 | N/A — 无事件序 | SA-R6-1 | N/A — 文档变更串行于 change |
| S-sync | SA-R9-1 | N/A — 同步是存在性核对非阈值 | N/A — 无容量上限断言 | N/A — 无二进制协议 | N/A — 全量覆盖非乱序消息 | SA-R9-1（故意不同步） | N/A — 单向同步脚本串行执行 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 改 design§0 → 权威源 grep → 同步 Cursor/ZCode → 三处 grep |
| verify | `grep "填写顺序" <三处 design.md>` |
| 完成层 | L3 |
| 禁止 | 只改权威源不宣称同步完成 |

## 闭环门闩

| 字段 | 值 |
|------|-----|
| 门闩 | Cursor 与 ZCode 派生 skill/规则副本含本 change 关键句 |
| verify | 增量说明含 sdd-spec-acceleration + 三处 design 填写顺序 |
| 禁止 | 只更新 README 不更新 templates |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | 删 design「填写顺序」标题 | SA-R1-1 检索失败 | SA-R1-1 |
| 回滚 | 恢复 | 复绿 | SA-R1-1 |
| 种红 | 暂时移走 qc-report 模板 | SA-R4-1 `test -f` 失败 | SA-R4-1 |
| 回滚 | 恢复文件 | 复绿 | SA-R4-1 |
| 种红 | 暂时还原 Cursor design 为无「填写顺序」副本 | SA-R9-1 三处一致失败 | SA-R9-1 |
| 回滚 | 恢复同步文件 | 复绿 | SA-R9-1 |
| 证据 | 命令+输出入 evidence/ | 非口头 | falsifiability.md（R1）；falsifiability-SA-R2-1 / R4-1 / R6-1 / R9-1.md |
