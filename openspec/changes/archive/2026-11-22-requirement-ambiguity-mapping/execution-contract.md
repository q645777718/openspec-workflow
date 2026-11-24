# 执行契约：requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`
**attempt**: 1

## Tickets（串行 · blocking edges）

### T00 — 模板与样例

- **Title**: clarify/proposal/拆解模板 + order-export 示例
- **What it delivers**: §2′/§2″/§3 来源/§7；proposal 维度 4 引用；拆解 §8；样例同步
- **执行者**: engineering-backend-architect
- **Blocked by**: —
- **Status**: done
- **attempt**: 1
- **implementation notes**: 已落 templates/ 与 docs/examples/order-export/clarify.md
- **Acceptance criteria**:
  - [x] 模板三节与样例存在
- **落地文件集**:
  - `templates/clarify.md`
  - `templates/proposal.md`
  - `templates/requirements-decomposition.md`
  - `docs/examples/order-export/clarify.md`

### T01 — ambiguity-scan 与 clarify 扩展

- **Title**: 校验器
- **What it delivers**: check_ambiguity_scan；clarify 来源/Agent 推断；八件套；selftest 三坏样本
- **执行者**: engineering-backend-architect
- **Blocked by**: T00
- **Status**: done
- **attempt**: 1
- **implementation notes**: scripts/verify.py
- **Acceptance criteria**:
  - [x] 子命令可运行；三坏样本抓住
- **落地文件集**:
  - `scripts/verify.py`

### T02 — 规则接线

- **Title**: AGENTS/WORKFLOW/glossary
- **What it delivers**: advisory 第 9 类；Phase 0 步骤与自检；术语三条
- **执行者**: engineering-backend-architect
- **Blocked by**: T01
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] commands 39/39
- **落地文件集**:
  - `AGENTS.md`
  - `WORKFLOW.md`
  - `docs/glossary.md`

### T03 — 本 change 产物与证据

- **Title**: 活动 change 全套产物 + evidence
- **What it delivers**: clarify 用新模板；evidence/ambiguity/*；coverage/test-results/quality-metrics
- **执行者**: engineering-backend-architect
- **Blocked by**: T02
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] ambiguity-scan/clarify 对本 change PASS
- **落地文件集**:
  - `openspec/changes/requirement-ambiguity-mapping/evidence/**`
  - `openspec/changes/requirement-ambiguity-mapping/architecture-fitness.md`

### T04 — 收口

- **Title**: selftest + all/strict + 运行时副本
- **What it delivers**: 全绿；revision/copies PASS
- **执行者**: engineering-backend-architect
- **Blocked by**: T03
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] selftest 绿；commands 差集空
- **落地文件集**:
  - `runtime-skills/sdd/SKILL.md`
  - `runtime-skills/workflow-conductor/SKILL.md`

## W0 — Walking Skeleton

- **DoD 层**: L3
W0 N/A — 无跨进程；量具自证。

## 闭环门闩

闭环 N/A — 无跨 seam 业务主路径；规则集量具变更。
