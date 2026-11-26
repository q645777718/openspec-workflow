# Review Report: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**Fixed point**: 当前工作区（HEAD `b8de1ee` + 未提交文档修改；本 change 产物为未跟踪）
**审核范围**: `git diff -- AGENTS.md CURSOR.md WORKFLOW.md docs/ext/rule-packs.md docs/glossary.md openspec/ext/rule-packs.json runtime-skills/sdd/SKILL.md runtime-skills/workflow-conductor/SKILL.md`；未跟踪 change 目录全文
**结论**: `pass`
**返工模式**: `—`
**attempt**: `1`
**被审产物集**: 规则层 `AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md`；配置 `openspec/ext/rule-packs.json` / `docs/ext/rule-packs.md`；派生副本 `runtime-skills/sdd/SKILL.md` / `runtime-skills/workflow-conductor/SKILL.md`；入口 `CURSOR.md`；change 产物 `specs/tool-evidence-hygiene/spec.md` / `design.md` / `execution-contract.md` / `acceptance-samples.md` / `evidence/test-results.md` / `workpad.md`

> 本报告只对上述覆盖范围成立；`pass` **不等于**“代码没有问题”。

## Standards

- 三处权威章节均使用既有标题风格与术语（与 `docs/glossary.md` 一致），未造同义词。
- 派生副本只新增短链与派生标记更新，未改写规则正文；符合“副本不得独立演进”。
- **判断项（advisory）**：`WORKFLOW.md` 操作节的“至多短重试一次”是行为纪律，无法机械断言；属文本约定，非代码缺陷。

### 本轴未覆盖

- **正确性缺陷**：本流水线**无归属角色**（规约集登记的已知空白；触发条件 = 为其设立角色的 change 被提出）。本轴只核对文档与配置形状，不替代 `testing-reality-checker` 的诊断单。
- **安全漏洞专项测试 / 渗透测试**：本轴不做；该类在本流水线**无归属角色**。
- **性能退化**：性能基准支援角色只出证据、不评判；本轴不判定性能退化。

## Spec

- R1 三落点：规则文档决策节、执行文档操作节、词汇表术语均存在，职责不复制 → 符合。
- R2 core 挂载：`rules_pack.py verify` PASS，三锚点可解析 → 符合。
- R3 派生副本：`verify.py revision` 复算 `eda8abd798d8`，两份副本标记一致；`copies` sha256 一致 → 符合。
- R4 不新增门禁：`git diff` 未见 gate-id 或分级改动；硬规则第 9 条为短链，不改变既有义务 → 符合。

### 追踪链核对

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | pass | `clarify.md §0″` INT-1 → REQ-1 |
| REQ → design / ADR / selection | pass | `design.md` §3 候选 B、§4 S1–S2；selection N/A |
| REQ → task → AS / 测试 | pass | T01–T04；AS-TEH-1..6 |
| 测试证据 → REQ | pass | `evidence/test-results.md` 四个校验器 PASS（rc=0） |

### 本轴未覆盖

- **正确性缺陷**：无归属角色（同上）。
- **安全专项**：无归属角色；本轴只核对文档是否声明“不 hook 进程/不修根因”，不做安全测试。
- **性能退化**：不判定。

## Architecture & Risk

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | N/A | 纯规则文档，无 QAS fitness 文件；`architecture.md` 已给 QAS 与 N/A 声明 |
| 高优 QAS fitness | pass | `python3 scripts/rules_pack.py verify` / `verify.py revision` |
| Seam 影响面 | N/A | 无模块边界或跨进程结构 |
| ADR 一致性 | N/A | 无新增/修改 ADR |

### Finding

| # | 类别 | 位置 | 发现 | 依据 | 建议 |
|---|------|------|------|------|------|
| AR-1 | 可运维性 / 残留风险 | 派生副本 | 副本位于用户作用域，若用户未授权同步则运行时不生效 | AGENTS「运行时副本是派生副本」 | 归档报告显式登记为残留风险；下次 change 复查 revision |
| AR-2 | 失败模式 | `WORKFLOW.md` 操作节 | Aborted 纪律无机械断言，只能靠审查 | test-quality R3 | 保持 advisory；不新增假门禁 |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| 数据所有权 | N/A | 无数据实体 |
| 边界与耦合 | pass | 锚点 seam 与副本 seam 已定义 |
| 安全 | N/A（已登记） | 无密钥/输入面；进程级拦截为非目标 |

### 隔离状态

- 独立 sub-agent：否（`degraded`，同一主会话产出）
- 只读工具：是（仅读文件与运行校验器）
- 未隔离时不得宣称独立验证

### 本轴未覆盖

- **正确性缺陷**：无归属角色（已知空白）。
- **安全漏洞专项测试 / 渗透测试**：无归属角色；架构级检查不替代安全专项。
- **性能退化**：性能基准支援角色只出证据、不评判；本轴不判定。
- **真实宿主行为**：未验证 Agent 在真实 Cursor/ZCode 会话中是否遵守该纪律。

## 代码质量度量

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A | 无代码变更 |
| 复杂度 | N/A | 无代码变更 |
| 重复率 | N/A | 无代码变更 |
| 公共 API 文档 | N/A | 无 API |
| 依赖/安全 | N/A | 无新增依赖 |

## Operations Readiness

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | pass | 规则层 + 副本同步；`verify.py revision/copies` PASS |
| Rollback | pass | 回退文档改动并重算 revision 即可；无数据迁移 |
| Observability | N/A | 纯规则层，无运行时指标 |
| Capacity | N/A | 无容量语义 |
| Failure modes | pass | 锚点漂移/副本未同步/副本篡改均有校验信号 |
| Runbook | pass | 同步与复算步骤写在 `WORKFLOW.md` 与 `design.md §15` |

## limitations

- 本结论基于未提交工作区；change 目录为未跟踪文件。
- 行为纪律（Aborted 处置、够用即停）无法由本仓库机械证明，只能证明规则已注入。
- `isolation=degraded`：三轴由同一会话产出，不得宣称独立验证。

## 结论声明

本结论只对上述覆盖范围成立；`pass` 不等于“代码没有问题”。

## 台账建议（只声明，不写台账）

- G4 行建议：结论 `pass`、mode `—`、attempt `1`、`verified=true`（本报告由审查角色产出，独立性降级已在报告声明）；被审产物集与 baseline 由主 Agent 记录。
