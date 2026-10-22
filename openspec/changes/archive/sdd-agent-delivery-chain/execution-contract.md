# Execution Contract: sdd-agent-delivery-chain

**Change**: `sdd-agent-delivery-chain`
**Status**: designed
**Owner**: —
**输入**: proposal.md、design.md、规约、acceptance-samples.md
**范围权威**: Phase 0 共同理解（用户确认 1）
**Blocked by（change 级）**: G2 pass + verified
**联调回修上限（本 change）**: 3（规则集自测；可覆盖声明）
**发布校验**: 本 change **声明需要**同步到运行时副本（派生发布面）→ 适用发布校验票 T05

## 0. 切片说明

- 串行；规则集文档/专家/脚本变更。
- W0 跨权威源与派生副本 → **L3**，不可仅 L1 宣称完成。
- 契约左移：本 change 无业务 OpenAPI；规则集「专家/模板契约」在 S2 human-ok 前不开实现票（Phase1 产物本身即契约）。

## 1. W0 — 专家骨架三处探测

- **Title**: testing-integration 边界骨架 + 三处可见
- **What it delivers**: ADC-R7-1 薄路径；证明 S-roster/S-sync
- **Blocked by**: G2 pass
- **Status**: ready-for-agent
- **执行者**: engineering-backend-architect（规则集）
- **attempt**: 0
- **DoD 层**: L3
- **AS refs**: ADC-R7-1, ADC-R8-2
- **落地文件集**:
  - `agents/testing-integration.md`（及 `.opencode/agents/` 镜像若适用）
  - `AGENTS.md` 清单增量句
- **Acceptance criteria**:
  - [ ] experts 相关检查不因缺边界段失败（骨架完整）
  - [ ] 三处副本命中探测句 `testing-integration`
  - [ ] 证据入 workpad

## 2. T01 — 扩写既有专家与路由

- **Title**: PM / 架构 / FE / BE 边界 + AGENTS/WORKFLOW 路由
- **What it delivers**: ADC-R1（规程侧）、R2、R3、R5/R6 分流与触发文案骨架
- **Blocked by**: W0
- **Status**: ready-for-agent
- **DoD 层**: L1
- **AS refs**: ADC-R1-1, ADC-R2-1, ADC-R3-1, ADC-R5-1, ADC-R6-1
- **落地文件集**:
  - `agents/product-manager.md` 等四专家边界
  - `AGENTS.md` / `WORKFLOW.md`
- **Acceptance criteria**:
  - [ ] ADC-R1-1 / R2-1 / R3-1 / R5-1 / R6-1 检索绿

## 3. T02 — 新建三专家全文

- **Title**: testing-integration / integration-diagnosis / release-verification
- **What it delivers**: ADC-R4, R5, R6, R7
- **Blocked by**: T01（可与 T01 同会话串行：先路由后全文）
- **Status**: ready-for-agent
- **DoD 层**: L1
- **AS refs**: ADC-R4-1, ADC-R5-1, ADC-R6-1, ADC-R7-1
- **落地文件集**:
  - `agents/testing-integration.md`
  - `agents/integration-diagnosis.md`
  - `agents/release-verification.md`
  - `.opencode/agents/` 镜像
  - `AGENTS.md` 计数 16
- **Acceptance criteria**:
  - [ ] 三文件边界含结构不变量与职责禁写 verified
  - [ ] 清单计数与文件数一致

## 4. T03 — 模板与 workpad 槽

- **Title**: 需求拆解模板；design 条件节；契约联调/发布样板；workpad 迭代槽
- **What it delivers**: ADC-R1 模板、R2、R9 升格落模板
- **Blocked by**: T02
- **Status**: ready-for-agent
- **DoD 层**: L1
- **AS refs**: ADC-R1-1, ADC-R2-1, ADC-R9-1
- **落地文件集**:
  - `templates/` 下相关模板（含新建需求拆解模板）
  - workpad 相关模板或规程说明
- **Acceptance criteria**:
  - [ ] 条件强制与联调/发布样板可检索
  - [ ] ADC-R9-1 仍成立

## 5. T04 — verify 机械门禁

- **Title**: 交付链检查 + ERROR/WHY/FIX + selftest 样本
- **What it delivers**: ADC-R8-1
- **Blocked by**: T03
- **Status**: ready-for-agent
- **DoD 层**: L2
- **AS refs**: ADC-R8-1
- **落地文件集**:
  - `scripts/verify.py`（及配置若需）
- **Acceptance criteria**:
  - [ ] 好样本 PASS
  - [ ] 种红 FAIL 且含 FIX 提示
  - [ ] 可证伪证据入 evidence/

## 6. T05 — 发布校验（派生副本同步）

- **Title**: 同步 Cursor + ZCode + revision；发布检查报告纪要
- **What it delivers**: ADC-R8-2；本 change 声明的「运行时副本发布面」
- **Blocked by**: T04
- **Status**: ready-for-agent
- **执行者**: release-verification（规程）+ 实现者执行同步
- **DoD 层**: L3
- **AS refs**: ADC-R8-2
- **落地文件集**:
  - Cursor / ZCode 派生目录
  - 派生 skill 增量说明 / revision
- **Acceptance criteria**:
  - [ ] 三处探测句绿
  - [ ] revision 已更新
  - [ ] 简短发布检查纪要（同步范围、风险、冒烟=三处 rg）入 workpad 或 evidence/

## 7. 闭环门闩

- **Title**: 主路径全链路签字
- **Blocked by**: T05
- **DoD 层**: L3
- **AS refs**: ADC-R8-1, ADC-R8-2, ADC-R7-1
- **Acceptance criteria**:
  - [ ] DoD 清单勾选
  - [ ] 可证伪证据齐
  - [ ] Non-Goals 未误完成（无 runtime SDK）

## 8. 集成与验收

- [ ] W0 L3
- [ ] Pass-state gating
- [ ] Maker ≠ Checker
- [ ] WIP=1
- [ ] 联调回修：本规则集自测若失败，诊断摘要 + 迭代计数入 workpad，上限 3
