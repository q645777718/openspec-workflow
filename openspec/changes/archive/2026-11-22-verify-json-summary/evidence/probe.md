# Evidence: verify-json-summary

**Change**: `verify-json-summary`
**Ticket**: T01
**Date**: 2026-11-22

## T-JSON-01 — JSON 可解析

```text
$ python3 scripts/verify.py all --json --change verify-json-summary
exit=0
keys ['change_filter', 'fail', 'pass', 'rows', 'skip']
counts 29 0 1
row_keys ['check', 'lines', 'status']
```

## T-JSON-02 — 计数一致

```text
$ python3 scripts/verify.py all --json --change verify-json-summary
counts 29 0 1

$ python3 scripts/verify.py all
PASS=29 FAIL=0 SKIP=1
「OpenSpec 产物齐全」: pass
「业务门禁通过」: pass
```

## T-EXIT-01 / T-ERR-01 — 退出码与失败行

```text
$ python3 scripts/verify.py all --json --change does-not-exist
exit=1
fail 1
['change-filter']
```

失败行包含未知 change 的明确原因，而不是空 JSON 或人类文本混入。

## T-JSON-03 — 单检查 JSON

```text
$ python3 scripts/verify.py revision --json
exit=0
1 0 0
revision
```

## T-COMPAT-01 — 人类输出未改变

```text
$ python3 scripts/verify.py all
exit=0
PASS=29 FAIL=0 SKIP=1
「OpenSpec 产物齐全」: pass
「业务门禁通过」: pass
```

## T-PRES-01 — presence 负样本

```text
$ mv openspec/changes/verify-json-summary/evidence/coverage-matrix.md /tmp/vj-coverage-matrix.md
$ python3 scripts/verify.py presence --change verify-json-summary
exit=1
❌ presence: FAIL
ERROR: verify-json-summary status=in-progress 缺 coverage-matrix.md
WHY: 阶段产物存在性 fatal；缺文件不可 SKIP 绕过

$ mv /tmp/vj-coverage-matrix.md openspec/changes/verify-json-summary/evidence/coverage-matrix.md
$ python3 scripts/verify.py presence --change verify-json-summary
exit=0
PASS=1 FAIL=0 SKIP=0
```
