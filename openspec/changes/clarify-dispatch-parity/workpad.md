Mac:/Users/amireux/Documents/project/openspec-workflow@nogit
target=/Users/amireux/Documents/project/openspec-workflow@nogit
change=clarify-dispatch-parity

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |
|---------|-----------|---------------|------|------|---------|--------|----------|

## 进度

| change | phase | agent | ticket | attempt |
|--------|-------|-------|--------|---------|
| clarify-dispatch-parity | B0–B7 修复复验 | main | parity-core | 2 |

- B0：改前基线写入 `evidence/pre-change-baseline.json`
- B2：四态派发 + 三类 decision_type + 恢复同题 / 改答
- B3：record_kind / accepted_scope 分栏
- B4：decision-consistency（advisory；C --strict）— 入口 Path 崩溃已修；子进程实测
- B5：profiles.slim；P4 Code Review 锚点已修；`--action implement|diagnose` inject
- B6：`clarify_parity_accept.py` 子进程复验 → `evidence/acceptance-report.json`；ticket-accept 错→对
- B7：终报更新；install-agent-runtime + 本地提交（不推送）

### Refactor 收口

| ticket | status | note |
|--------|--------|------|
| T01 | N/A | 纯一致性分支与错误信息，无构造/重复提取空间；理由=逻辑已在测试钉死 |
| T02 | N/A | scoped 过滤为单点改动；理由=无额外可读性债 |
| T03 | done | 标记覆写路径统一 FAIL/PASS 写入，去掉残留 PASS 歧义 |
| T04 | done | 成功链抽到 parity_chain_fixture，accept 判据与 phase rc 绑定 |
| T05 | N/A | 交付物与证据整理；理由=无实现重构对象 |

### 申报（删除 / 改名）

### Confusions

- 真实 Cursor/ZCode 弹窗本轮标未验证（定案第 4 条）
- 宿主账单未测
- 活动 change 未 init decision gate ⇒ 对本 change 的 verify decision-consistency 为 SKIP（夹具另证）
- 台账门禁记录行无 pass 结论 ⇒ gate-bindings 为空对象（不伪造 verified）
