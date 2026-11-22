# 验收样本集: codegraph-architect-impact

**产出者**: Phase 1（testing-acceptance-author 协同）  
**消费方**: Phase 3  
**纪律**: 与 design 同轮；规则集变更样本；无路径写入规约正文。

| 判据 | 层 | verify | 正常路径 | 边界/异常路径 |
|------|----|--------|----------|----------------|
| CG-R1-1 | L1 | 检索规则文档：三触发+证据可复跑+分级出口+G2 advisory+非状态源 | 均命中 | 删三触发 → 失败 |
| CG-R2-1 | L1 | 检索执行文档：Phase1/体检步骤+增量 sync+禁默认全量 index | 均命中 | 删禁全量句 → 失败 |
| CG-R3-1 | L1 | 检索 design/proposal 模板证据节 | 命中 | 删节标题 → 失败 |
| CG-R4-1 | L1 | 检索架构师边界强制评估 | 命中 | 删强制句 → 失败 |
| CG-R5-1 | L1/L2 | 技能目录存在；config design+independent 引用；计数与 allowlist 一致 | 一致 | 计数漂移 → 失败 |
| CG-R6-1 | L2 | `scripts/ensure-codegraph.sh --check`；mcp 模板含钉死版本 | PASS | 破坏 pin → FAIL |
| CG-R7-1 | L1 | 词汇表三术语+Avoid | 齐备 | 缺术语 → 失败 |
| CG-R8-1 | L1 | Phase2 检查项含 advisory 证据核对 | 命中 | 删除 → 失败（记录为规程缺口） |
| CG-R9-1 | L1 | 场景文档 ≥2 | 齐备 | 不足 → 失败 |
| CG-R10-1 | L1 | 本规约 DoD 含副本同步条 | 命中 | 删除 → 失败 |
| CG-R6-2 | L3 | W0：ensure --check + status/init + explore 输出入 evidence | 有命令+输出 | 缺输出 → 失败 |

## Failure↔AS

| 失败模式 | AS |
|----------|-----|
| 未 bootstrap | CG-R6-1 / CG-R6-2 |
| 模板无证据节 | CG-R3-1 |
| 规程无禁全量 index | CG-R2-1 |
| 技能计数漂移 | CG-R5-1 |
| 副本未同步 | CG-R10-1（降级声明可） |
| 场景不足 | CG-R9-1 |

## seam × 边界类

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 |
|------|----------|--------|------------|------------|------------|----------|------------|
| S-TriggerPolicy | N/A 缺理由 → 规程违规 | 三触发边界 | 纯私有 helper 不强制 | 非法触发编造 | N/A | 删三触发句 | N/A — 文档 |
| S-EvidenceShape | 缺证据节 | N/A 合法 | 路径进 specs（既有 fatal） | 空命令冒充 | N/A | 删节标题 | N/A |
| S-ToolChain | 缺 pin | semver 钉死 | @latest 唯一口径禁止 | 坏脚本 | N/A | 破坏 pin | ensure 可重入 |
| S-SkillBridge | 缺技能目录 | config 双挂载 | 计数不一致 | 空 SKILL | N/A | 删技能 | N/A |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | pin → ensure --check → init/status → explore → evidence |
| VERIFY | CG-R6-1 + CG-R6-2 |
| 完成层 | L3 |
| 禁止 | 仅改文档声称已接线却无脚本/模板 |

## 闭环门闩

| 字段 | 值 |
|------|-----|
| 门闩 | R1–R10 权威源绿 + W0 证据 + 场景 + 副本或降级 |
| VERIFY | 矩阵 fatal + DoD |
| 禁止 | vendor 引擎；新造 fatal 门禁 id；引入第二图谱产品 |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | 暂时删除 design 模板证据节标题 | CG-R3-1 检索失败 | CG-R3-1 |
| 回滚 | 恢复标题 | 复绿 | CG-R3-1 |
| 种红 | 破坏 pin 文件 semver | ensure --check FAIL | CG-R6-1 |
| 回滚 | 恢复 pin | PASS | CG-R6-1 |
| 证据 | 命令+输出入 evidence/ | 非口头 | falsifiability*.md |
