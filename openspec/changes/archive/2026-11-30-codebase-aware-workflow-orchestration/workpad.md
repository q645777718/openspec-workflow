mengjialedeMacBook-Pro:/Users/mjl/Documents/project/openspec-workflow@cc1d9ce
target=/Users/mjl/Documents/project/openspec-workflow@cc1d9ce
change=codebase-aware-workflow-orchestration

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |
|---------|-----------|---------------|------|------|---------|--------|----------|
| G0 | CONTEXT+ADR+clarify+assumptions+open-questions | 944adbbb6397 | pass | — | 1 | 2026-11-30T07:44:54Z | true |
| G2 | specs+contract+design+samples+inventory+attack+depth+human-brief+selection+architecture+test-strategy+trace+fitness | ed3f4771ec10 | pass | — | 1 | 2026-11-30T09:10:00Z | true |
| G3 | specs+contract+evidence | 97e06212b043 | pass | — | 2 | 2026-11-30T09:11:00Z | true |
| G4 | N/A: 独立代码审查报告（语义审查，无静态产物集） | d3c8f266c2b6 | pass | — | 1 | 2026-11-30T09:12:00Z | true |
| G5 | archive 目录内容 | ebc312beec2b | pass | — | 1 | 2026-11-30T09:20:00Z | true |

## 进度

| change | phase | agent | ticket | attempt |
|--------|-------|-------|--------|---------|
| codebase-aware-workflow-orchestration | 0 | product-manager | T01-audit | 1 |
| codebase-aware-workflow-orchestration | 0 | product-manager | T05-ledger | 1 |
| codebase-aware-workflow-orchestration | 0 | agents-orchestrator | Q1-Q5-decisions | 1 |
| codebase-aware-workflow-orchestration | 0 | product-manager | shared-understanding-v1 | 1 |
| codebase-aware-workflow-orchestration | 0 | independent-reviewer | G0-review | 1 |
| codebase-aware-workflow-orchestration | 1 | engineering-backend-architect | slice-1-codegraph-lifecycle | 1 |
| codebase-aware-workflow-orchestration | 1 | engineering-software-architect | slice-2-discovery-architecture-reuse | 1 |
| codebase-aware-workflow-orchestration | 1 | engineering-backend-architect | slice-3-context-injection | 1 |
| codebase-aware-workflow-orchestration | 1 | independent-reviewer | acceptance-review-1 + fixes | 1 |
| codebase-aware-workflow-orchestration | 1 | agents-orchestrator | CB09-gate + Phase1/2 artifacts | 1 |

### 申报（删除 / 改名）

无。

### Confusions

1. **源材料曾缺失（已解决）**：审计初期《项目认知、CodeGraph 自动加载与代码复用优先》与 CB01–CB15
   正文未提供；用户后续已提供全文并落盘（见 #12），范围闭包已通过。
2. **阶段职责冲突**：指令 §十七 的 Phase 2/4 描述与 AGENTS.md/WORKFLOW.md 的冻结六阶段不一致；
   已登记 Q1，推荐按冻结契约做活动映射，等待用户裁决。
3. **G0 曾为 blocked 的理由（已解除）**：当时缺 CB 原文与真实用户确认两项输入；
   两项均已解决（CB 全文落盘、6 条 host-native 决策批准），当前等待独立复核后写 pass。
4. **环境限制**：本机透明加密层使部分文件对 `cat`/Read 返回密文、对 `python3` 返回明文；
   审计统一用 `python3` 读取，避免把密文误判为缺失。该限制已登记为工具取证已知边界。
5. **审计发现（非本 change 引入）**：基线 `verify all` 已有一处 G3 哈希漂移
   （unified-human-decision-orchestration 台账 44d0c9c67696 ≠ 复算 11a66adecd25）。
6. **pending phase-0 决策不阻塞 phase-1（实测）**：临时 change 中 phase-1 PASS、phase-0 FAIL。
   已登记为差距矩阵 F1；这是“用户未答仍可继续”的直接证据。
7. **phase-0 等待态被判 FAIL 而非 blocked（实测）**：同一 pending 让 phase-0 与 start 失败，
   Phase 0 入口死锁。已登记 F2；修复方向 = 等待态返回 blocked(exit 2)+三段式 brief。
8. **status 枚举缺 blocked**：ADR-0002 把 blocked 列为一等状态，但 `.openspec.yaml` status
   只接受 aligned/designed/approved/in-progress/reviewed/archived。已登记 F3。
9. **决策登记通道的历史**：早期 5 条曾以 terminal 通道登记为 PRESENTED（无批准）；
   后续已用真实 AskUserQuestion 重新登记为 6 条 APPROVED（见 #13），旧记录已 CANCELLED。
10. **脚手架结构性矛盾（F4）**：`new_change.py` 在 Phase 0 就生成 design.md/specs 模板，
    导致 reports/specs/architecture/constituent-depth/business-landing 在本 change 上 FAIL；
    这是“未对齐却被迫呈现设计产物”的机制矛盾，不是本次改造引入的语义缺陷。
11. **G0 blocked 不阻塞 Phase 1（历史复现，已修复）**：审计阶段曾复现“G0=blocked 但 phase1 PASS”；
    现已由 codebase-aware 门禁与 G0 独立评审修复，当前 G0=pass。见 evidence/gate-probe.txt 与 cb09-gate.md。
12. **源材料已齐备**：用户提供 CodeGraph 指令全文（14 任务 + CB01–CB15 条款），已落盘
    `evidence/source/codegraph-directive.md`；CB09/11/12 定义已确认。CB 完成度：
    15 PASS / 0 PARTIAL（v3 独立验收 PASS）。
13. **运行时副本已同步（用户授权）**：`~/.zcode/skills/openspec-sdd/SKILL.md` 与
    `~/.cursor/skills/sdd/SKILL.md` 派生 revision 已更新为 `23e939aa332a`，两份逐字节一致
    （verify revision/copies 均 PASS）。证据：evidence/runtime-copy-sync.md。
14. **决策证据链**：Q1–Q5 与基线 v1 共 6 条 APPROVED，trust=host-native、adapter=zcode、
    由真实 AskUserQuestion 产生（evidence/decision-requests.json）。终端通道的重复请求已 CANCELLED。
    早期 5 条的 hash 绑定于答复前草稿（gate_hash e4e1…）；基线 v1 绑定于最终哈希（9938…），
    以后者为准。CB 原文到达前，CB 验收保持 NOT_EVALUATED。

15. **归档门禁的结构限制**：`flow_gate archived` 报 FAIL —— G0/G2/G3 的配置路径指向
    `openspec/changes/{name}`，归档后实际在 `archive/<date>-{name}` 下找不到；G5 glob
    也不含日期前缀。物理归档、规约同步、状态 `archived`、G5 归档清单哈希均已记录，
    该 FAIL 属门禁路径解析限制，不是产物缺失。
