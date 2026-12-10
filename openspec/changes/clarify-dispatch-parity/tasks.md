# Tasks: clarify-dispatch-parity

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 本轮要交付 | 集合/单票/PASS 修复回归 + 正式入口成功链 + proposal/tasks/VM/DoD |
| 票数 / 主路径 | 4 张；主路径 T04 正式入口链 |
| 明确不做 | 遗漏验收标准自动识别；真实弹窗/账单 |

## 任务清单

- [x] T01 集合边界分判与选择性继承（consistency.py + 正式 CLI 反例）
- [x] T02 单票 scoped 验收与 change 级总检隔离（flow_gate ticket-accept）
- [x] T03 PASS 标记覆写（正确→错误→修正）
- [x] T04 正式入口成功链（NEEDS_DECISION→恢复→phase3 rc=0→assemble→票验收）与验收判据修正
- [x] T05 本 change 交付物 proposal/tasks/Validation Matrix/DoD + 专项回归证据
