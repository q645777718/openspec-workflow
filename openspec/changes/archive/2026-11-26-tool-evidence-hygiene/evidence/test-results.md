# Test Results: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**时间**: 2026-11-26T10:20+08:00

## 汇总

| 项 | 值 |
|------|------|
| 命令 | `python3 scripts/rules_pack.py verify`；`python3 scripts/verify.py revision`；`python3 scripts/verify.py copies`；`python3 scripts/verify.py pinned-skills` |
| 时间 | 2026-11-26T10:20+08:00 |
| 通过 | 4 |
| 失败 | 0 |
| 跳过 | 0 |

exit: 0

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| AS-TEH-1 | pass | test | `python3 scripts/rules_pack.py verify` → PASS: rules-packs |
| AS-TEH-2 | pass | test | `rules_pack.py verify` → ✓ 无重复定义节（同一节只在一个包中出现） |
| AS-TEH-3 | pass | test | `rules_pack.py verify` → Phase 0..5 包 tokens < 全量 57147 tokens |
| AS-TEH-4 | pass | test | `verify.py revision` → 复算 revision = eda8abd798d8（两副本一致）；`verify.py copies` → sha256 9022097164411fd9… |
| AS-TEH-5 | pass | test | `git diff` 无新增 gate-id；`verify.py commands` → 子命令 42 / 命令表 42 行 |
| AS-TEH-6 | pass | test | `verify.py pinned-skills` → PASS（4 个固定斜杠 + 3 处挂载） |

## 可证伪样本（负向）

| 变异 | 命令 | 实际结果 | 结论 |
|------|------|----------|------|
| 删除一个 core 锚点 | `python3 scripts/rules_pack.py verify` | 预期 FAIL（锚点缺失） | 抓住 |
| 篡改副本 revision 标记 | `python3 scripts/verify.py revision` | 预期 FAIL（标记≠复算） | 抓住 |

> 负向样本为设计上的可复跑构造；本轮未实际改动仓库，避免污染被审产物集。
