# Coverage Matrix: requirement-ambiguity-mapping-sync-fix

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-INDEX | INDEX 有行 | 负：清单无 #19 | T-SF-01 | L1 | `rg -n requirement-ambiguity-mapping openspec/specs/INDEX.md` → 命中；evidence/syncfix/index-rg.txt | passing |
| REQ-STATUS | status synced | 负：status=spec'd | T-SF-02 | L1 | `rg -n "^status:" openspec/specs/requirement-ambiguity-mapping/spec.md` → synced；evidence/syncfix/status-rg.txt | passing |
| REQ-GRADE | VM advisory | 负：仍标 fatal | T-SF-03 | L1 | `rg -n "AM-R1-1.*advisory" openspec/specs/requirement-ambiguity-mapping/spec.md` → 命中；evidence/syncfix/grade-rg.txt | passing |
| REQ-SAMPLES | 三坏样本 | 负：同类凑数 | T-SF-04 | L1 | `python3 scripts/verify.py selftest` → 抓住三类；evidence/verify-selftest.txt | passing |
| REQ-SAMPLES | P0/坏例子 | 负：P0 缺例子；优雅处理 | T-SF-05 | L1 | 同上 selftest | passing |
| REQ-QC | QC 模板节 | 负：缺 Mechanical checks | T-SF-06 | L1 | `rg -n "Mechanical checks" openspec/changes/requirement-ambiguity-mapping-sync-fix/qc-report.md` → 命中 | passing |
