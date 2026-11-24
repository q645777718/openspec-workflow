# Archive Report — evidence-based-selection-order

**归档时间**: 2026-11-23T08:40+0800
**结论**: archived

## 交付摘要

- templates §0 / design 证据列 / architecture-fitness 指针（预落承接）
- `check_selection_order` advisory + selftest 三坏样本（删§0 / 外查无改变 / 纯外部候选）
- 接线：命令表 **41/41**；AGENTS advisory **11** 类；glossary 三术语；Phase 1 ①″ + Phase 2 检查项
- 本 change selection-matrix §0 落「先查本地 → 再决定是否外查」
- 归档前 `verify.py --change evidence-based-selection-order all`：**PASS=38 FAIL=0**
- 随后写入 `evidence/verify-all*.txt` 会使 G3 哈希漂移；归档只读，以归档前 PASS=38 + selftest 三坏样本为准（见 L-B-EV）
- revision=`360fb48e5ba7`；runtime 副本已同步
- 未改 `.opencode/skills/**`；未新开第二套选型文档

## 共享规约

- capability `evidence-based-selection-order` → INDEX #21；sha12=`23051f50d177`

## 遗留风险

| ID | 问题类别 | 落点 | 触发条件 |
|----|----------|------|----------|
| L-B-ISO | isolation=degraded | qc/review | 有独立编排时可重跑 QC/Review |
| L-B-EV | 末次 verify-all 写入后 G3 哈希未重冻 | evidence/verify-all*.txt vs workpad G3 | 审计本归档时以归档前 PASS=38 + selftest 为准；禁止就地改 |
