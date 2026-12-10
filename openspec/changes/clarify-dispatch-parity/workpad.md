Mac:/Users/amireux/Documents/project/openspec-workflow@nogit
target=/Users/amireux/Documents/project/openspec-workflow@nogit
change=clarify-dispatch-parity

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |
|---------|-----------|---------------|------|------|---------|--------|----------|

## 进度

| change | phase | agent | ticket | attempt |
|--------|-------|-------|--------|---------|
| clarify-dispatch-parity | B0–B7 实现 | main | parity-core | 1 |

- B0：改前基线写入 `evidence/pre-change-baseline.json`
- B2：四态派发 + 三类 decision_type + 恢复同题 / 改答
- B3：record_kind / accepted_scope 分栏
- B4：decision-consistency（advisory；C --strict）
- B5：profiles.slim；/sdd 显式 slim；flow_gate 默认 full
- B6：`clarify_parity_accept.py` → `evidence/acceptance-report.json`；真实宿主未验证
- B7：终报 `evidence/FINAL-REPORT.md`；待 install-agent-runtime + commit

### 申报（删除 / 改名）

### Confusions

- 真实 Cursor/ZCode 弹窗本轮标未验证（定案第 4 条）
- 宿主账单未测
