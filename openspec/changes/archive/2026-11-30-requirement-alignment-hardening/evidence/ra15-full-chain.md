# RA15 新链路：访谈 → 签名基线 → 设计 → 开发 → 测试 → 知识更新

- change: `ra-e2e-demo`
- workdir: `/private/tmp/ra15-e2e`
- decision: `dec-b33effea9882bd54` (trust=terminal, responder=ra-e2e-harness)
- findings: 4 (independent 4, reviews 1), digest `2fc013293e097f8f`
- requirement gate: **PASS**
- tamper after plain-hash recompute: **caught**

## 实际命令与输出

| step | command | exit |
|---|---|---|
| req_ctl init --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py init --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --json` | 0 |
| req_ctl context --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py context --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --target /private/tmp/ra15-e2e/project --json` | 0 |
| req_ctl ask --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py ask --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --class A --text Which slug rules do the existing tests assert? --evidence project/tests/test_slug.py --json` | 0 |
| req_ctl answer --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py answer --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --id Q1 --answer punctuation collapses, spaces collapse, unicode folds --source user_answer --json` | 0 |
| req_ctl ask --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py ask --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --class C --text Should non-ASCII text be transliterated or dropped? --json` | 0 |
| req_ctl answer --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py answer --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --id Q2 --answer fold to ASCII, drop what cannot fold --json` | 0 |
| req_ctl ask --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py ask --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --class B --text Which implementation technique? --answer stdlib unicodedata.normalize + regex --source user_decision --json` | 0 |
| req_ctl require --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py require --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --kind goal --text Exported titles become URL-safe slugs --source user_input --acceptance AS-1..AS-3 --json` | 0 |
| req_ctl require --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py require --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --kind constraint --text No third-party dependency --source user_input --json` | 0 |
| req_ctl require --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py require --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --kind solution --text Normalize with unicodedata + regex --source user_decision --json` | 0 |
| req_ctl require --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py require --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --kind fact --text Existing tests define the desired slug shape --source config_test_fact --evidence project/tests/test_slug.py --json` | 0 |
| req_ctl review --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py review --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --role testing-acceptance-adversary --independent --scope requirement baseline --evidence evidence/ra08-independent-review.json --json` | 0 |
| req_ctl findings-import --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py findings-import --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --file /private/tmp/ra15-e2e/findings.json --json` | 0 |
| req_ctl baseline --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py baseline --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --decision dec-pending --confirmed-by ra-e2e-harness --require-independent --json` | 1 |
| req_ctl close --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py close --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --id F4 --resolution strip leading/trailing separators --closed-by testing-acceptance-adversary --json` | 0 |
| req_ctl baseline --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py baseline --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --decision dec-b33effea9882bd54 --confirmed-by ra-e2e-harness --require-independent --json` | 0 |
| req_ctl status --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py status --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --require-signature --require-independent --json` | 0 |
| target tests (red) | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 -m unittest discover -s tests -v` | 1 |
| target tests (green) | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 -m unittest discover -s tests -v` | 0 |
| req_ctl context --change-dir | `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 /Users/mjl/Documents/project/openspec-workflow/scripts/req_ctl.py context --change-dir /private/tmp/ra15-e2e/openspec/changes/ra-e2e-demo --target /private/tmp/ra15-e2e/project --json` | 0 |

## 关键输出

### target tests (red) (exit 1)

```
----------------------------------------------------------------------
Ran 3 tests in 0.002s

FAILED (failures=3)
```

### target tests (green) (exit 0)

```
----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## 诚实声明

- 基线决策由决策 broker 以 `terminal` trust 由本 harness 签发，**不是人类弹窗**；真实宿主原生批准的证据仍是 RA09。
- 签名密钥是本次运行生成的临时测试密钥（workdir 内、0600），用于验证 HMAC 闭环；生产密钥须由用户放在仓库之外并通过 `OPENSPEC_REQUIREMENT_HMAC_KEY_FILE` 提供。
- 决策记录内部的 `actor` 字段由 broker 统一记为 `human`；真实来源以 `responder=ra-e2e-harness` / `trust=terminal` 为准。
