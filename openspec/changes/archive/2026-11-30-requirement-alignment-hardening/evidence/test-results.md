# Test Results

## 全量回归

```text
命令: python3 -m unittest discover -s tests -p 'test_*.py'
Ran 424 tests in 72.343s

OK (skipped=5)
exit=0
```

## RA08 / RA14 / RA15 定向

```text
命令: python3 -m unittest tests.test_requirements tests.test_ra_scenarios tests.test_ra_hardening_closure tests.test_requirement_gate tests.test_ra_full_chain
Ran 48 tests in 2.451s

OK
exit=0
```

覆盖：findings 入 store 且被哈希覆盖（含 blocking 默认 true、重复导入升级、blocking 关闭需 `closed_by`、
review 独立性/role 关联）、签名有效/错钥/无钥/重算明文哈希被拒、旧基线回滚被拒、
gate 有签名 PASS / 无签名 FAIL、全链 E2E。

## RA15 新全链 E2E（不是复用 CB14）

```text
命令: python3 scripts/e2e/ra_full_chain.py --workdir /tmp/ra15-e2e --json
{
  "status": "PASS",
  "gate": "PASS",
  "tamper_caught": true
}
exit=0
```

链路：`req_ctl init/context/ask/answer/require/review/findings-import`
→ blocking finding 未关时 `baseline` **REJECTED**（exit 1）
→ `close --closed-by` → `baseline`（签名）→ `status`
→ `python3 -m unittest discover`（red: 3 failures；green: OK）
→ 知识刷新（写入 `CONTEXT.md` 后重跑 `context`，指纹变化）
→ `_requirement_gate` PASS；篡改后重算明文哈希被签名拒绝。
证据：`evidence/ra15-full-chain.md`、`evidence/ra15-run.json`、`evidence/ra15-requirements.json`（4 findings）。

## requirement-ledger 校验器

```text
命令: python3 scripts/verify.py requirement-ledger
⏭️  requirement-ledger: SKIP
   无 requirement_hardening 活动 change
PASS=0 FAIL=0 SKIP=1
```

说明：该 change 已归档，校验器只扫描活动 change，因此为 SKIP；RA 门禁证据由上面的全链 E2E 与定向测试提供，不把 SKIP 当 PASS。
