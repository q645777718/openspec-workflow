# Execution Contract: acceptance-coverage-anti-lazy

**Status**: in-progress  
**Owner**: —（规则集文档票，主 Agent 执行）  
**输入**: proposal / design / specs / acceptance-samples  
**HITL**: 用户授权一路至归档（覆盖 Phase 2/4 停顿）  
**角色锁**: 改 spec 须作废 G2（本轮用户已授权连续推进）

## 0. 切片说明

- W0 N/A：无跨进程运行时；纯规则集  
- 串行文档票  

## T01 — 专家与清单

- **Title**: 新增验收对抗者 + AGENTS 16→17  
- **执行者**: —  
- **Blocked by**: —  
- **Status**: ready-for-agent  
- **attempt**: 0  
- **DoD 层**: L1  
- **落地文件集**:
  - `.opencode/agents/testing-acceptance-adversary.md`
  - `agents/testing-acceptance-adversary.md`
  - `AGENTS.md`
  - `agents/testing-acceptance-author.md`
  - `.opencode/agents/testing-acceptance-author.md`
- **AS refs**: VAC-R2-1  
- **Acceptance criteria**:
  - [ ] 专家文件含完整边界段  
  - [ ] AGENTS 计数=文件数=17  
  - [ ] 样本作者边界含清单义务  

## T02 — 规约同步与配置

- **Title**: 主规约 + config + 模板 + 词汇表 + WORKFLOW  
- **Blocked by**: T01  
- **执行者**: —  
- **Status**: ready-for-agent  
- **attempt**: 0  
- **DoD 层**: L1  
- **落地文件集**:
  - `openspec/specs/acceptance-coverage-completeness/spec.md`
  - `openspec/specs/criterion-authorship/spec.md`
  - `openspec/specs/gate-quality/spec.md`
  - `openspec/config.yaml`
  - `templates/equivalence-inventory.md`
  - `templates/acceptance-attack-list.md`
  - `templates/missed-test-probes.md`
  - `templates/acceptance-samples.md`
  - `docs/glossary.md`
  - `WORKFLOW.md`
  - `scripts/invariants.json`
- **AS refs**: VAC-R1-1, VAC-R3-1, VAC-R4-1  
- **Acceptance criteria**:
  - [ ] G2 paths 含清单与攻击清单  
  - [ ] 模板可复制  

## T03 — 校验器与副本

- **Title**: verify 接线 + 运行时副本同步  
- **Blocked by**: T02  
- **执行者**: —  
- **Status**: ready-for-agent  
- **attempt**: 0  
- **DoD 层**: L1  
- **落地文件集**:
  - `scripts/verify.py`
  - `CURSOR.md`
  - （用户作用域）`~/.cursor/openspec-workflow/`、`~/.zcode/openspec-workflow/`、`~/.cursor/skills/sdd/SKILL.md`、`~/.zcode/skills/openspec-sdd/SKILL.md`
- **AS refs**: VAC-R5-1  
- **Acceptance criteria**:
  - [ ] `verify.py experts` / `delivery-chain` / 新检查 PASS  
  - [ ] revision 与副本对齐  
