# 验收样本集: command-style-dynamic-dispatch

**产出者**: Phase 1（testing-acceptance-author 协同）  
**消费方**: Phase 3  
**纪律**: 与 design 同轮；规则集变更样本；无路径写入规约正文（样本可引用资产角色与命令名）。

| 判据 | 层 | verify | 正常路径 | 边界/异常路径 |
|------|----|--------|----------|----------------|
| CSD-R1-1 | L1 | 检索规则文档：裁决权仅主 Agent + V1 覆盖 + 不改主责 + 不吞独立流程 | 四句均命中 | 删裁决权句 → 失败 |
| CSD-R2-1 | L1 | 解析配置清单 `dispatch_table` 行字段与专家∈清单 | 全行合法 | 缺 `id` 或 expert∉清单 → 失败 |
| CSD-R3-1 | L1 | 检索执行文档操作步骤 + 命令表派发入口 | 命中 | 删命令表行 → 失败 |
| CSD-R4-1 | L1 | 检索编排者职责边界禁止改下一跳 | 命中 | 删禁止句 → 失败 |
| CSD-R5-1 | L1 | 规则文档无完整旧「按需」触发表正文 | 仅链接或已删除 | 双份正文并存 → 失败 |
| CSD-R6-1 | L1 | 检索 priority 最小生效 + 其余登记禁止静默丢弃 | 命中 | 删待派义务 → 失败 |
| CSD-R7-1 | L1 | 检索 Command 三字段必填 | 命中 | 删字段句 → 失败 |
| CSD-R8-1 | L2 | `python3 scripts/verify.py dispatch` | fixture 好样本 PASS | 种红缺字段/非法 row-id FAIL+FIX |
| CSD-R8-2 | L2 | `python3 scripts/verify.py commands` | 派发子命令双向差集空 | 只改一侧 → FAIL |
| CSD-R9-1 | L1 | 场景文档 ≥2 且覆盖回流与支援命中/未命中 | 齐备 | 缺失或不足 → 失败 |
| CSD-R10-1 | L1 | 词汇表三术语 + `_Avoid_` | 齐备 | 缺术语或反例 → 失败 |
| CSD-R8-3 | L3 | 三处副本检索约定探测句（如 `dispatch_table` 或 `下一跳 Command`） | 均命中 | 仅权威源 → 失败（未授权则降级记录） |

## Failure↔AS

| 失败模式 | AS |
|----------|-----|
| 表外派发 | CSD-R8-1 异常 |
| 命令表声称有 dispatch 无实现 | CSD-R8-2 异常 |
| 旧按需双源 | CSD-R5-1 异常 |
| 编排者自改路由 | CSD-R4-1 异常 |
| 副本未同步 | CSD-R8-3 异常 |
| 场景不足 | CSD-R9-1 异常 |

## seam × 边界类

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 |
|------|----------|--------|------------|------------|------------|----------|------------|
| S-DispatchTable | CSD-R2-1（缺字段） | priority 并列：规程取稳定次序或显式并列规则（V1：数值最小；并列时任选一条并登记其余） | 清单外 expert | 非法 kind | 重复 `id` → 解析失败 | CSD-R5-1 双源 | N/A — 配置串行改 |
| S-CommandRecord | CSD-R7-1 / CSD-R8-1 缺字段 | 单条生效 | 多条同时生效违反 WIP | 畸形 row-id | 乱序写入以台账为准 | 种红缺字段 | N/A — 主 Agent 单写者 |
| S-VerifyDispatch | 无 Command 行 → 跳过或 PASS（无对象） | 布尔 PASS/FAIL | N/A — 无容量 | 非法 YAML 台账 | N/A — 检查序固定 | CSD-R8-1 种红 | N/A — 单进程校验器 |
| S-OrchestratorBoundary | CSD-R4-1 缺禁止句 | N/A | N/A | N/A | N/A | 删除禁止句 | N/A — 文档变更 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 配置清单可读表 → 校验器派发子命令对 fixture → 好 PASS / 种红 FAIL |
| VERIFY | `verify dispatch` + `verify commands` |
| 完成层 | L3 |
| 禁止 | 仅改执行文档命令表文字却无子命令实现 |

## 闭环门闩

| 字段 | 值 |
|------|-----|
| 门闩 | R1–R10 权威源绿 + CSD-R8-1/R8-2 证据 + 场景齐 + 副本（或降级声明） |
| VERIFY | 矩阵 fatal 项 + DoD |
| 禁止 | 引入图编排运行时；放宽并行；改阶段主责表 |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | fixture Command 去掉 `row-id` 或写入表外 id | CSD-R8-1 FAIL | CSD-R8-1 |
| 回滚 | 恢复合法 Command | 复绿 | CSD-R8-1 |
| 种红 | 命令表有派发入口但 SUBCOMMANDS 无对应项（或反向） | CSD-R8-2 FAIL | CSD-R8-2 |
| 回滚 | 双侧对齐 | 复绿 | CSD-R8-2 |
| 证据 | 命令+输出入 evidence/ | 非口头 | falsifiability*.md |
