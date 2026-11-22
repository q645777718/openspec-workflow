# Evidence Probe: intent-adaptive-intake

**Change**: `intent-adaptive-intake`
**Date**: 2026-11-22
**说明**: 下列为**可复跑命令骨架**。完整 stdout 见同目录 `verify-selftest.txt` / `verify-runs.txt`；门禁写完后的最终 `all` 见 change 根目录 `verify-final.log`（不进 G3 覆盖集）。

## T-INTAKE-01 — intake 合规

```text
$ python3 scripts/verify.py intake --change intent-adaptive-intake
# 期望：✅ intake: PASS
# 期望行含：intent-adaptive-intake/clarify.md: profile=ok reqs=5
```

## T-INTAKE-02 / soft — 非 strict ADVISORY

```text
$ # selftest 内 soft_dir 夹具（类型必答维 Missing）
$ python3 scripts/verify.py selftest
# 期望片段：✅ selftest intake 非 strict：PASS + ADVISORY 行
```

## T-TRACE-01 — trace 全覆盖

```text
$ python3 scripts/verify.py trace --change intent-adaptive-intake
# 期望：✅ trace: PASS
# 期望行含：requirement-trace.md (G2): 5 行
# 期望行含：evidence/requirement-trace.md (G3): 5 行
```

## T-WIRE-01 — commands 含 intake/trace

```text
$ python3 scripts/verify.py commands
# 期望：✅ commands: PASS（子命令集合含 intake、trace）
```

## T-WIRE-02 / all — 业务分段含检查

```text
$ python3 scripts/verify.py all --change intent-adaptive-intake
# 期望：输出中出现 intake / trace 行
# 期望：PASS=… FAIL=0 …；workpad 须「核对 5 行门禁记录」
```

## T-AT00-01 / T-EX-01 — selftest

```text
$ python3 scripts/verify.py selftest
# 期望：✅ selftest 好样本全过
# 期望：✅ selftest 模板报告字段可解析：qc-report
# 期望：✅ selftest 模板报告字段可解析：review-report
# 期望：✅ selftest seed 夹具进度计数为 1
# 期望：✅ selftest intake 非 strict：PASS + ADVISORY 行
# 期望：退出码 0
```

## 样例审阅（REQ-EXAMPLE）

- `docs/examples/order-export/clarify.md`：含 ## 0. 需求画像与适用性列（实现已对齐）
- `docs/examples/order-export/requirement-trace.md`：存在 REQ 追溯表
