# Coverage Matrix: acceptance-coverage-closure

**Change**: `acceptance-coverage-closure`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-1 | 分母三缺一 | 负：缺第三项阻断全过 | V-R1-1 | L1 | `python3 -m unittest tests.test_acceptance_coverage_closure` → S1 PASS | passing |
| REQ-2 | CLI 溯源 | 负：无 log_path 自报 | V-R2-1 | L1 | `evidence/runs/V-R2-1.jsonl` + S2 harness | passing |
| REQ-2 | 边界拒绝 | 负：rc!=0 无 CONFLICT | V-R2-2 | L1 | `evidence/runs/V-R2-2.jsonl` + S3 harness | passing |
| REQ-2 | 连续链 | 负：跨票拼接 | V-R2-3 | L1 | `evidence/runs/V-R2-3.jsonl` + S4 harness | passing |
| REQ-3 | 公共 done | 负：step1 仅 blockers=["C"] | V-R3-1 | L2 | `flow_gate done --profile slim` → `evidence/final-round/<RUN_ID>/s5-step1.done.json` / `s5-step3.done.json` | passing |
| REQ-4 | 幂等重验 | 负：step2 重建 C 票 | V-R4-1 | L2 | `evidence/final-round/<RUN_ID>/s5-step*.rework.json` | passing |
| REQ-4 | NA+缺环境 | 负：INV-SYNC not_evaluated | V-R4-2 | L1 | `evidence/acceptance-report.json#scenarios.S6` | passing |
| REQ-5 | 干净检出 | 负：缺 unittest.stderr | V-R5-1 | L2 | `unittest` + `acceptance_closure_accept.py` → `evidence/runs/V-R5-1.jsonl` | passing |
