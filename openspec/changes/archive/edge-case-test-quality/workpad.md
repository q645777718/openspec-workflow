mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@cbff4ff1cfe1
> **环境戳旧值保留行**（纪律 ⑨）：本 change 开工时为 `effb241ccf6a`（Phase 3 修改规则层后 `revision` 变化）。
mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@effb241ccf6a
target=/Users/mjl/.zcode/workspace/default/openspec-workflow@87732905dd86
change=edge-case-test-quality

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 |
|---------|-----------|---------------|------|------|---------|--------|
| G0 | 变更清单 + 提案 + 领域模板（`CONTEXT.md`，本次无改动）+ 本次新增决策记录（本次无新增 ADR） | d312c2d09c04 | pass | — | 1 | 2026-10-10T00:45+0800 |
| G2 | 规约集（`test-quality` + `gate-quality` delta）+ 契约 + 设计说明 + 验收样本集（5 个成员） | 0992987ce458 | pass | — | 1 | 2026-10-10T01:05+0800 |
| G3 | 规约集 + 契约 + 实现产物集（8 个成员：`docs/glossary.md` / `WORKFLOW.md` / `AGENTS.md` / `scripts/verify.py` / `scripts/invariants.json` / 两份 delta 规约 / 契约） | b0aa6b445e4d | pass | — | 1 | 2026-10-10T01:40+0800 |
| G4 | 实现产物集 + 规约集（7 个成员：5 个实现文件 + 两份 delta 规约） | 7054831848f5 | pass | — | 1 | 2026-10-10T02:00+0800 |
| G5 | 归档目录内容清单（不含 `workpad.md`）+ 同步结果（新增 `test-quality` 共享规约 + 更新 `gate-quality`） | 01fbbceefaea | pass | — | 1 | 2026-10-10T02:20+0800 |

（G5 被审产物集含“归档目录内容清单 + 同步结果”，配置清单未声明静态 glob ⇒ 校验器报“不可复算”，不判失败。G3/G4 的被审产物集合含"实现产物集"，配置清单未为其声明静态 glob ⇒ 校验器按语义报"不可复算"，不判失败。G5 记录行待归档后写入。）

## 进度

| change | phase | agent | ticket | attempt | 动作 | 时间戳 |
|--------|-------|-------|--------|---------|------|--------|
| edge-case-test-quality | 0 | `product-manager` | — | 0 | Phase 0：用户指令「结合这个项目补充极端测试的质量要求」= 为流水线建立极端场景测试的**要求项**（现状仅 deny-list）；范围 = 边界类清单 + 覆盖义务 + 可证伪证据义务 + 接线 | 2026-10-10T00:15+0800 |
| edge-case-test-quality | 1 | `engineering-software-architect` + `testing-acceptance-author` | — | 0 | Phase 1：`proposal.md`（§6 源条目 G1–G5 + §7 映射表 + §8 原理上限 ④）/ `design.md`（Seam=「一条测试是否放行」+ 删除测试 + 与 `tdd` 技能的**范围/深度**分工）/ `specs/test-quality/spec.md`（R1–R5、6 项验证项、6 对双向样本）+ `specs/gate-quality/spec.md`（delta：R8 + AC11 + `V2-R8-1` + 样本）/ `tasks.md` / `execution-contract.md` / `acceptance-samples.md` | 2026-10-10T00:40+0800 |
| edge-case-test-quality | 2 | `project-manager-senior` | — | 1 | Phase 2 质检（只审不修）：7 项 fatal 机械项**全通过**（`verify.py scope` / `specs` 复跑取证）；对抗性语义维度五类逐类给结论（边界条件 fatal 通过；非功能性面/异常路径 N/A 显式记录；隐藏假设/过度具体 advisory 已记录）；6+1 对双向样本齐备；术语入表复核 advisory（3 条待 T01）；运行时副本按**降级条件**声明「不生效」。**结论 = `pass`**，路由 Phase 3 | 2026-10-10T01:05+0800 |
| edge-case-test-quality | 3 | `engineering-backend-architect` | T01–T05 | 1 | Phase 3 实现（改动前已备份至 `/tmp/ectq-backup-*`）：**T01** 词汇表新增 3 条术语（`边界类`/`极端场景`/`可证伪证据（测试）`，各含 `_Avoid_`）；**T02** `WORKFLOW.md` 命令表补 `test-quality` 行 + Phase 1 边界类覆盖义务 + Phase 2 清单增 2 项 fatal + Phase 3 步骤/出口条件（3→5）+ Phase 4 排他声明增「测试质量」维度；`AGENTS.md` 门禁分级段「五项→七项」并加 Phase 3 出口 5 项；**T03** `scripts/verify.py` 新增 `test-quality` 子命令 + 2 条坏样本；**T04** `scripts/invariants.json` 仅措辞登记（不新增类目）；**T05** 集成验收：`verify.py all` **11/11**、`selftest` 抓住全部坏样本、`test-quality` PASS。**T06 运行时副本**：需用户授权；本机 `invariants.json` 登记的是模板作者路径（不存在）⇒ `revision` 报 SKIP，用户实际副本未登记 ⇒ 按降级条件 | 2026-10-10T01:40+0800 |
| edge-case-test-quality | 4 | `engineering-code-reviewer` | — | 1 | Phase 4 双轴审查（只审不修）：**Standards 轴** —— 12 坏味道逐项判定，无硬性违规；1 项 💭（`_phase_span` vs `_section` possible Duplicated Code，属判断项，已给复看条件）；**Spec 轴** —— `test-quality` R1–R5 与 `gate-quality` R8 逐条符合，无遗漏 / 无 scope creep / 未发现实现错误；**「测试质量」维度按新规则显式处置**（落入 Spec 轴；目标项目测试无可审对象；Phase 4 测试轴机械判据登记为已知空白）；两轴均含「本轴未覆盖」（正确性缺陷 / 安全漏洞 / 性能退化 = 无归属角色）。**结论 = `pass`**，路由 Phase 5 | 2026-10-10T02:00+0800 |
| edge-case-test-quality | 5 | `engineering-technical-writer` | — | 1 | Phase 5 归档与同步：`test-quality` 共享规约**新增**（`status: synced`）+ `gate-quality` 共享规约**diff 合并**（新增 R8，`status: synced`）；`INDEX.md` 更新（同步记录 + 能力清单 sha256：`test-quality` = `562e9efaf1a7`、`gate-quality` = `39b14dbb121f`）；change 目录移入 `openspec/changes/archive/`（只读）；写 G5 基线；`.openspec.yaml` → `archived` | 2026-10-10T02:20+0800 |

### Confusions

- **（已解决）与 `tdd` 技能的张力**：技能正文写着"而不是每个 edge case"，与本 change 的"每个适用边界类要覆盖"表面冲突。解法：技能决定**范围**（测哪些 seam），本 change 决定**深度**（认可的 seam 上覆盖哪些类），两者分属不同维度。已写入 `test-quality` 的 Implementation Notes，避免被 drift 检测误判为"同一事实两个值"。
- **（未解决）Phase 4 测试轴无机械判据**：双轴审查现状均不审测试，本 change 只在排他声明处要求显式声明该维度，未建"测试质量 → 审查轴"的可解析映射；已登记为原理上限 ③，触发条件 = 下一次出现"测试质量问题未被任何轴承接"时。
- **（待用户拍板）运行时副本同步**：需用户显式授权；未授权按降级条件处理（显式声明"运行时不生效"）。
