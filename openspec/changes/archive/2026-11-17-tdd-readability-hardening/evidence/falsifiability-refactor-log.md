# 可证伪证据：refactor-log

## 种红计划

1. **B-TLR-R2-1**：收口行 `| T01 | done | |`（空自述）→ 期望 `verify.py refactor-log` FAIL。  
2. **B-TLR-R4-1**：临时移走 companion 目录 → 期望 FAIL「缺技能」。  
3. 恢复后好样本 → PASS。

## 实测（Phase 3）

| 命令 | 结果 |
|------|------|
| 将 T01 改为空自述后 `python3 scripts/verify.py refactor-log` | FAIL：`T01 收口行为空自述/空理由` |
| 恢复 workpad 后同命令 | PASS（T01–T04 done 合规） |
| `python3 scripts/verify.py skill-count` | PASS（33/4 口径） |
| `python3 scripts/verify.py skills` | PASS（上游 tdd 字节未改；基线已含 companion） |
