# Capability: spec-acceleration

## Purpose

让 OpenSpec SDD 规则集支持「AI 按结构化步骤写详细 Spec、人工逐步确认与对抗评审、测试样本可追溯落码」，降低前期人工梳理成本，且不引入第二状态源。

## Requirements

### R1 分步白盒与渐进承诺

系统 SHALL 在 design 模板文首提供 S1–S5 填写顺序；上游步骤未 human-ok 不得宣称下游完成；上游修改后下游 MUST 标为 stale，带 stale 不得进入 G2。

### R2 需求侧对抗

系统 SHALL 在 Phase 0 出口要求「需求对抗清单」至少 5 条（隐含假设/边界/可测验收/歧义/NFR）及人工确认记录，否则不得进入 propose。

### R3 HITL 类型化与带风险放行

系统 SHALL 仅认 HITL 载荷：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief。Agent MUST NOT 因返工次数静默放行。

### R4 评审硬隔离与语义对抗

系统 SHALL 提供 QC 报告模板，含 isolation 声明与一致性/遗漏/过度设计三节；对抗节未填（无 finding 且无 N/A）不得判 pass。默认要求 new-context；降级须声明。

### R5 逻辑流与设计探针

系统 SHALL 在 design 模板提供「主路径逻辑流（逐步）」节（跨 seam 必填）与可选 probe 声明位。

### R6 Scratch→Promote 与角色锁

系统 SHALL 规定：HITL 设计确认前可用 scratch；确认后再写入正式 change 目录。Phase 3 修改规约 MUST 先作废 G2（角色锁）。

### R7 验收样本同轮与测试追溯

系统 SHALL 要求 AS 与 design 同轮非空；AS 含层列、Failure↔AS、seam×边界类表；契约票含 AS refs；Phase 3 测试名可追溯 AS-id；种红证据绑 AS-id。

### R8 自愈门禁环与 resume

系统 SHALL 在 Phase 3 规程写明：基线→红测→绿码→verify→evidence→done；连续失败可 blocked。workpad 宜含 resume 三行（phase / waiting-for / next-cmd）。

### R9 派生副本同步

规则变更类 DoD MUST 含：Cursor 与 ZCode 运行时副本已同步且派生 revision 已更新。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| SA-R1-1 | design 模板含 S1–S5 与 stale 纪律 | 静态检索模板文首节 | 命中「填写顺序」与「stale」 | G2/G3 | fatal |
| SA-R2-1 | Phase 0 需求对抗出口成文 | 静态检索规程 Phase 0 | 命中「需求对抗」与「≥5」或等价 | G2 | fatal |
| SA-R3-1 | 类型化 HITL 与禁静默放行 | 静态检索规程 | 四类载荷均出现且禁静默放行成文 | G2 | fatal |
| SA-R4-1 | QC 模板含 isolation 与三节对抗 | 静态：模板存在性 + 节标题 | isolation + 一致性/遗漏/过度设计均存在 | G2 | fatal |
| SA-R5-1 | design 含逻辑流与 probe 节 | 静态检索 design 模板 | 「主路径逻辑流」「设计期探针」节存在 | G2 | fatal |
| SA-R6-1 | Scratch→Promote 与角色锁成文 | 静态检索规程 | 两处机制均有定义句 | G2 | fatal |
| SA-R7-1 | AS/契约含追溯字段 | 静态检索 AS 与契约模板 | 层列、Failure↔AS、AS refs 均存在 | G2 | fatal |
| SA-R8-1 | 自愈环与 resume 成文 | 静态检索 Phase 3 规程 | 「自愈门禁环」与 resume 三行要求存在 | G2 | fatal |
| SA-R9-1 | 三处派生副本关键句一致 | 命令：三处副本检索 | 权威源与 Cursor、ZCode 均命中「填写顺序」 | G3/G5 | fatal |

## Definition of Done

- [ ] R1–R8 对应模板/规程已写入权威源（可机械核对为 true）
- [ ] W0：三处 design 模板均含「填写顺序」
- [ ] 运行时副本已同步，且其派生标记的 `revision` 已更新（Cursor SDD skill 入口与 ZCode openspec-sdd skill）
- [ ] 双向样本与边界类适用项已覆盖本 capability 新增验证项
- [ ] 可证伪：种入「删除填写顺序标题」缺陷 → 对应检查变红 → 回滚复绿，证据为命令+输出
- [ ] 本 change 全部 fatal 验证项通过；advisory 已记录结论
- [ ] 范围未超出 proposal Non-Goals

## Test Strategy

### 双向样本（good / bad）

| ID | 必过 G（构造） | 必失败 B（构造） |
|----|----------------|------------------|
| G-SA-R1-1 / B-SA-R1-1 | 模板含「填写顺序」与「stale」 | 删除该节后检索无命中 |
| G-SA-R2-1 / B-SA-R2-1 | Phase0 规程含「需求对抗」出口 | 删除该段后检索无命中 |
| G-SA-R3-1 / B-SA-R3-1 | 四类 HITL 载荷均成文 | 删掉 `ACCEPT_WITH_RISKS` 定义后缺一类 |
| G-SA-R4-1 / B-SA-R4-1 | QC 模板含 isolation 与三节标题 | QC 模板文件缺失 |
| G-SA-R5-1 / B-SA-R5-1 | design 含「主路径逻辑流」节 | 删除该节后无命中 |
| G-SA-R6-1 / B-SA-R6-1 | 规程含 Scratch→Promote 与角色锁 | 删除角色锁句后无命中 |
| G-SA-R7-1 / B-SA-R7-1 | AS 含层列与 Failure；契约含 AS refs | 契约无 AS refs 字段 |
| G-SA-R8-1 / B-SA-R8-1 | Phase3 含「自愈门禁环」 | 删除该条后无命中 |
| G-SA-R9-1 / B-SA-R9-1 | 三处副本均含「填写顺序」 | 仅权威源有、Cursor 副本被还原旧版 |

### 既有验证项缺口登记

- 无追溯项。触发条件 = 其下次被修改。
