# 需求拆解：verify-honesty-and-scope

**需求源模式**: B（`prd-input.md` · 本会话）  
**知识库**: `AGENTS.md` · `WORKFLOW.md` 门禁质量 · `openspec/config.yaml` gates · `scripts/verify.py`  
**状态**: Phase 0 待用户确认共同理解（全流程授权：推荐默认采纳；硬停仅 G0 确认 / G2 QC / G4 审查）

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 校验结果三分计 | 汇总必须分列 PASS / FAIL / SKIP；**禁止**把 SKIP 算进「通过」；进程非 0 仅当存在 FAIL | P0 |
| BP2 | all 与 selftest 共用清单 | 同一套检查项集合；好样本全 PASS；已知坏样本在**预期**检查处 FAIL | P0 |
| BP3 | 缺必需证据不放行 | 业务变更缺少门禁所需证据 ⇒ 对应检查 FAIL（不得 SKIP 冒充过关） | P0 |
| BP4 | 重钉 G3 哈希覆盖集 | G3 = 规约集 + 契约 + 实现产物集（契约落地）+ `evidence/**`；**整份 workpad 不进哈希** | P0 |
| BP5 | 进度追加不影响结论 | 只改台账进度 / Confusions ⇒ G3 baseline 不变；改规约/契约/实现/evidence 任一 ⇒ 必须复核 | P0 |
| BP6 | 其它门禁本轮不扩 | 仅重钉 G3；G4/G5 paths 对齐写入 Non-Goals（触发=下次改该门禁覆盖集） | P0 |
| BP7 | `--change` 作用域 | CLI `--change <name>`；未传则扫全部活动 change；指定 A 时**只**查 A 目录，不扫其它活动 change | P0 |
| BP8 | 双结论出口 | 同一次 verify 打印：「OpenSpec 产物齐全」与「业务门禁通过」两段；任一 FAIL ⇒ 非 0 | P0 |
| BP9 | 规则集与配置同步 | 更新 `WORKFLOW.md` G3 被审产物集表述 + `openspec/config.yaml` G3 `artifacts`/`paths`；规则变更 DoD 含运行时副本同步（授权后） | P0 |

## 2. 跨能力业务交互

| ID | WHEN | THEN | 源能力 | 目标能力 | 失败策略 |
|----|------|------|--------|----------|----------|
| IX1 | `all` / `selftest` 打印汇总 | 必须分列 PASS/FAIL/SKIP；SKIP **不得**计入通过分母中的「已通过」 | 结果汇报 | 量具自证 | fatal（形状/汇总） |
| IX2 | 写入或复算 G3 baseline-hash | 覆盖集 = 规约+契约+实现落地+`evidence/**`；**不含** workpad | G3 核验绑定 | reconcile | drift / 门禁不成立 |
| IX3 | 调用方传入 `--change A` | 活动 change 相关检查只读 A；不得因 B 的坏报告使 A FAIL | 业务仓入口 | 报告/台账/completion 等 | 隔离失败 = FAIL（实现缺陷） |
| IX4 | 业务 change 缺必需证据文件 | 「业务门禁通过」结论为否；对应检查 FAIL | 证据完备 | 双结论出口 | 不放行 |
| IX5 | 一次 `verify`（含 `all`）结束 | 必须同时给出两段结论文案；任一段所含检查有 FAIL ⇒ 退出码非 0 | 双结论出口 | CI/Agent 门禁 | 非 0 |

- [ ] 无跨能力联动 —— **不适用**（上表已成文）

**需求对抗探针**：是否存在「结果诚实 / G3 绑定 / change 隔离」三能力并列却无 WHEN→THEN？→ 上表 IX1–IX5 关闭。

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| `verify.py` 汇总行（PASS/FAIL/SKIP 计数） | 校验器 Report | 人 / CI / selftest | 修复「SKIP 计通过」 |
| `verify.py --change <name>` | CLI | 业务仓入口 / Agent | 未传 = 全部活动 change |
| G3 `paths`（config） | `openspec/config.yaml` | `check_workpad` 复算 | 与 artifacts 语义一致 |
| 双结论块 | `verify.py` 输出 | 业务仓 / 流水线主 Agent | 两段人读+影响退出码 |
| `evidence/**` | Phase 3 测试一体化等 | G3 哈希集 | Q2=A |

## 4. 业务约束

- 规则变更类：规约 DoD 须含「运行时副本已同步且 revision 已更新」；未授权 ⇒ advisory 降级 + 死文档风险入台账
- 不削弱既有 G2 fatal / Maker≠Checker / 可证伪证据纪律
- 机制术语写入 `docs/glossary.md`；本 change 领域摘要可进 `CONTEXT.md`
- 串行 WIP=1；不引入并行派发

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| G3 去掉 workpad 后「状态在台账」被误读为「哈希也要含台账」 | 文档打架 | WORKFLOW/config/glossary 同步改写；明确门禁记录仍写 workpad、只是不当被审内容 |
| `evidence/**` 空目录或仅占位 | 哈希不稳 / 假绿 | Phase 1 钉：无 evidence 时 G3 集合仍须含规约+契约+实现；缺必需证据由业务检查 FAIL |
| `--change` 漏接到某子命令 | 仍扫到 B | selftest：指定 A + 污染 B ⇒ A 的 reports 仍 PASS |
| 好样本 selftest 因清单统一暴露既有失败 | 合并受阻 | BP2 合并标准：修到 good 全过、bad 在预期处失败 |
| 只改 G3、G4 仍不可复算 | 债务残留 | Non-Goals + 触发条件登记 |

## 6. Non-Goals（整包 · 用户接受推荐）

1. 本轮**不**重钉 G4/G5 的 `paths` 全量可复算（触发条件 = 下次改该门禁覆盖集的 change）  
2. **不**把 workpad 进度段做「半文件哈希」（已否决 Q1-B）  
3. **不**自动把其它活动 change 当依赖扫入（已否决隐式依赖）  
4. **不**拆成两个独立 CLI 子命令才给双结论（已否决 Q4-B）  
5. **不**追溯修复历史已归档 change 的台账哈希  
6. **不**新增大阶段 / 不引入外部编排运行时  

## 7. 业务落地映射

> 本 change 改的是**流水线校验器与门禁绑定**（规则集 + `verify.py`），按业务结果↔机制↔验收成文。

| ID | 业务结果 | 方案机制 | VM/样本映射（Phase 1 钉 ID） |
|----|----------|----------|------------------------------|
| BL1 | 人/CI 不再把跳过当成通过 | 汇总分列 PASS/FAIL/SKIP；修复计数公式 | G-/B- 汇总形状 |
| BL2 | 改实现或测试证据必须重过 G3；只写进度不用重过 | G3 paths 重钉；workpad 出局 | G3 drift 样本 |
| BL3 | 指定 A 不受 B 污染 | `--change` + change_dirs 过滤 | 隔离样本 |
| BL4 | 缺证据不能放行 | 必需检查缺文件 = FAIL；双结论第二段为否 | 缺证据 FAIL 样本 |
| BL5 | all 与 selftest 同一把尺 | 共用检查清单；selftest 夹具对齐 | selftest 绿/红 |

## 8. 需求对抗清单（≥5）

| ID | 对抗问题 | 处置 |
|----|----------|------|
| AA1 | SKIP 是否仍应在「无活动 change」等环境下合法存在？ | **接受假设**：环境类 SKIP 保留；但汇总不得计为通过；缺必需证据不得用 SKIP |
| AA2 | 去掉 workpad 后 G3 如何证明「结论写在台账」？ | **改需求澄清**：台账仍是状态权威与门禁记录落点；只是**不**进入 baseline 覆盖集 |
| AA3 | `evidence/**` 是否包含无关草稿导致无意义 drift？ | **接受假设**：Q2=A 全进；纪律靠 Phase 3 只写正式证据；Non-Goals 不做内容语义过滤 |
| AA4 | 多活动 change 且未传 `--change` 时，B 坏是否应让总跑失败？ | **接受假设**：未传 = 全部活动 change，B 坏 ⇒ 总 FAIL（与现状「全扫」一致）；隔离只在指定 A 时生效 |
| AA5 | 是否存在两能力并列无 WHEN→THEN？ | **关闭**：IX1–IX5 |
| AA6 | 「OpenSpec 产物齐全」与「业务门禁」边界是否会变成第三套门禁分级？ | **入 Non-Goals**：仅为输出分段与退出码聚合，**不**新增 gate-id |

## 9. Phase 0 决策摘要

| ID | 结论 | 标注 |
|----|------|------|
| Q1 | G3 = 规约+契约+实现+测试报告；整份 workpad 不进哈希 | **用户明确选择** A |
| Q2 | 测试报告 = `evidence/**` | **用户明确选择** A |
| Q3 | 指定 A 只查 A 自身目录 | **用户明确选择** A |
| Q4 | 一次 verify 两段结论；任一 FAIL 非 0；SKIP 不计通过 | **用户明确选择** A |
| Q5 | CLI `--change <name>`；未传扫全部活动 change | **用户明确选择** A |
| Q6 | 本轮只重钉 G3；G4/G5 另开 | **用户接受推荐** A |
| Q7 | Non-Goals 六条整包（§6） | **用户接受推荐**（全流程跟推荐） |
| Q8 | 其余边界按 §4–§5；对抗 AA1–AA6 | **用户接受推荐** |
