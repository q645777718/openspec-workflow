---
capability: intent-adaptive-intake
change: intent-adaptive-intake
status: spec'd
---

# 规约：intent-adaptive-intake（意图自适应摄入与追溯）

> 本规约只描述**规则与行为**，不出现文件路径与代码片段。凡引用资产一律使用**资产角色名**（规则文档 / 执行文档 / 配置清单 / 模板集 / 校验器 / 证据角色目录 / 运行时协议）。
> Validation Matrix ID：`IA-R<需求号>-<序号>`。

## Purpose

使 Phase 0 澄清产物携带**可机械核对的需求画像与编号 REQ**，并使每条 REQ 在 G2/G3 具备**可复跑追溯**；校验器以 **advisory**（可选升严）方式执行摄入与追溯检查，且命令表与规则文档声明可达。

## Requirements

### R1 需求画像与适用性网格（REQ-PROFILE）

澄清工作纸**必须**包含需求画像字段集（需求类型、变更面、风险等级、未知度、必答维度、可 N/A 维度及理由、本轮问题预算、停止条件），取值落在规则层声明的合法枚举；覆盖网格**必须**含适用性列；当类型/变更面映射要求某维度必答时，该维度不得处于「Missing 且无处置」。

澄清工作纸**必须**含至少一条编号 REQ，且每条含合法来源与非空验收信号。

### R2 REQ 追溯双相位（REQ-TRACE）

对每条已编号 REQ：

- **G2 相位**：追溯表须给出非空的设计/决策引用、任务引用、验收样本/测试引用；
- **G3 相位**：证据角色目录内的追溯副本须给出非空的验收样本/测试引用与证据引用；
- **禁止** G2 与 G3 共用同一追溯文件路径以致 Phase 3 更新废止 G2 基准；
- 验收样本映射中出现的样本 ID **不得**成为追溯表未引用的孤儿。

### R3 校验接线与分级（REQ-WIRE）

校验器**必须**提供摄入检查与追溯检查，并纳入「跑全部检查」与业务门禁分段；执行文档命令表与规则文档 advisory 覆盖**必须**声明二者。

默认：缺口只产生 advisory 记录且检查结论为通过；带升严选项时缺口必须失败。无适用澄清/追溯文件时允许跳过（不计通过）。

### R4 报告字段脚手架（REQ-AT00）

质检报告与审查报告模板中的「返工模式」「被审产物集」字段**必须**可被校验器字段解析器稳定提取；量具自证夹具的进度计数纪律**必须**可被度量检查观察到（种子进度为一条）。

### R5 样例与量具自证（REQ-EXAMPLE）

示例能力包与量具自证好样本**必须**体现需求画像与追溯形状；量具自证**必须**覆盖：非升严下缺口仅 advisory、升严下缺口失败，以及 R4 脚手架断言。

## Acceptance Criteria

- **AC1**：合规澄清通过摄入检查；缺处置 + 升严 ⇒ 失败。
- **AC2**：全部 REQ 在 G2/G3 追溯中覆盖；无孤儿样本映射。
- **AC3**：命令表与全部检查清单含摄入/追溯；属业务门禁分段。
- **AC4**：模板字段解析与种子进度断言在量具自证中通过。
- **AC5**：示例与好样本对齐新形状；selftest 绿。
- **AC6**：规则变更 DoD 含运行时副本同步条（见 Definition of Done）。

## Implementation Notes

- 检查实现与命令名由契约落地文件集与执行文档命令表维护；规约不写路径。
- 分级决策权威在规则文档；超时与操作步骤权威在执行文档。

## Test Strategy

1. 量具自证：好样本含 intake/trace PASS；坏样本在预期检查失败（strict）。
2. soft：非 strict 缺口 ⇒ PASS + ADVISORY。
3. 接线：commands 子命令集合含 intake/trace。
4. A-T00：模板字段与进度计数。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| IA-R1-1 | 需求画像与 REQ 条目形状 | 命令执行（摄入检查） | 合规澄清通过；缺必答处置 + 升严 ⇒ 失败 | Phase 3 / 量具自证 | fatal |
| IA-R2-1 | REQ 追溯全覆盖与分相位列 | 命令执行（追溯检查） | 全部 REQ 有行；G2 设计/任务/AS 非空；G3 测试/证据非空；无孤儿 AS | Phase 3 / 量具自证 | fatal |
| IA-R3-1 | 接线与分级 | 命令表差集 + all 输出 | 命令表与全部检查含摄入/追溯；非升严缺口不 FAIL；升严 FAIL | Phase 3 / 量具自证 | fatal |
| IA-R4-1 | A-T00 脚手架 | selftest 断言 | 返工模式/被审产物集可解析；种子进度计数为 1 | Phase 3 / 量具自证 | fatal |
| IA-R5-1 | 样例与好样本形状 | 样例审阅 + selftest | 示例含画像与追溯；好样本 intake/trace 通过 | Phase 3 / 测试一体化 | fatal |

## Definition of Done

- [x] R1–R5 均有实现落点；Validation Matrix 每条 Requirement ≥ 1 行 fatal（IA-R1-* … IA-R5-*）
- [x] 双向样本 G-/B- 覆盖本 change 新增验证项（见验收样本集）
- [x] `intake` / `trace` 已接入全部检查清单、命令表与规则文档 advisory 覆盖
- [x] 量具自证（selftest）绿，含 A-T00 与 soft/strict 摄入夹具
- [x] G2/G3 追溯分文件纪律已在配置清单与模板声明
- [x] 规约集内无文件路径与代码片段
- [x] 未扩大 Non-Goals（未升 fatal gate-id、未做 B/C、无第三方依赖）
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**  
  > **本轮出口**：用户已显式授权（仅限 `~/.zcode/skills/sdd/SKILL.md` 与 `~/.cursor/skills/sdd/SKILL.md`）并完成单向同步；两份副本权威派生标记均为 `revision` = `54d77f713788`（与规则集当前 `revision` 一致）。`python3 scripts/verify.py revision` → PASS。历史 changelog 中的旧 hex **不作为**当前 marker。
