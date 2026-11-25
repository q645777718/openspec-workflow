# 证据：intent 评测闭环加固（2026-11-25）

对应报告：[`../acceptance-report-intent-eval-hardening.md`](../acceptance-report-intent-eval-hardening.md)

所有日志由仓库内命令直接生成，可在同一 `master` + 本次工作区改动上复跑。

| 文件 | 命令 | 预期退出码 | 结果 |
|------|------|-----------|------|
| `unittest-intent.log` | `python3 -m unittest tests.test_intent_eval_v2 tests.test_intent_review tests.test_intent_sandbox tests.test_zcode_adapter tests.test_intent_gate tests.test_identity_verifier` | 0 | 90 tests OK |
| `unittest-all.log` | `python3 -m unittest discover -s tests -p 'test_*.py'` | 0 | 208 tests OK |
| `verify-selftest.log` | `python3 scripts/verify.py selftest` | 0 | PASS |
| `ext-selftest.log` | `python3 scripts/ext_selftest.py` | 0 | `ext_selftest: PASS` |
| `dataset-v2-check.log` | `python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v2` | 0 | 结构 PASS；评测资格 NOT ELIGIBLE |
| `dataset-v3-check.log` | `python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v3` | 0 | 结构 PASS；评测资格 NOT ELIGIBLE |
| `isolation-probe.json` | `python3 eval/intent/runner/run_blind.py --dataset-dir eval/intent/datasets/intent-v3 --split holdout --probe` | **2** | `independence_status=NOT VERIFIED`（无沙箱） |
| `verify-all.log` | `python3 scripts/verify.py all` | **2** | `PASS=18 FAIL=0 SKIP=21`；业务段 NOT EVALUATED（无活动 change 的既有语义） |
| `zcode-adapter-info.json` | `python3 eval/intent/runner/zcode_model_adapter.py --info` | 0 | provider=deepseek / model=deepseek-flash；无密钥 |
| `zcode-run.log` | `INTENT_MODEL_CMD=... run_blind.py … --case H01` | 0 | 1 条真实输出；30241 ms |
| `runs-zcode-deepseek/H01.md` + `manifest.json` | 同上 | — | 原始输出、输入/输出哈希、模型、时间、隔离探针、run_by、subset |
| `independence-zcode-deepseek.json` | 人工记录 | — | run_by == scored_by ⇒ NOT VERIFIED |
| `score-report.json` / `.md` / `score.stdout.json` | `intent_score.py score …` | **2** | NOT EVALUATED；五层状态齐全 |
| `runs-zcode-sandbox-full/`（9 条输出 + manifest） | 沙箱内全量真实运行 | 0 | RUN_COMPLETE；9/9 ok；隔离 VERIFIED；H05 attempt-1 保留 |
| `zcode-sandbox-run.log` | 上述运行日志 | 0 | 9 条 + H05 重试 |
| `sandbox/` + `sandbox-check.json` | `zcode_sandbox.py check` | 0 | 相对/绝对读取均被阻断 |
| `score-full-rubric.{json,md}` | `intent_score.py score`（全量） | **2** | NOT EVALUATED；9/9 rubric 诊断；维度分项 |
| `status-full-run.{json,md}` | `intent_status.py` | **2** | RUN_COMPLETE / LABELS_NOT_APPROVED / SCORING_PARTIAL / INDEPENDENT_SCORING_NOT_VERIFIED / isolation VERIFIED / overall NOT EVALUATED |
| `review/label-packet/` | `intent_review.py label-packet` | 0 | 审核包（无模型输出/运行者） |
| `review/scoring-packet/` + owner mapping | `intent_review.py scoring-packet` | 0 | 匿名评分包（无标签/模型/运行者） |
| `review/import-*-blocked.json` | `intent_review.py import-labels/import-scores` | **2** | 模板/标签未批准 ⇒ BLOCKED |
| `gate/gate-request.{json,md}`、`gate/host.json` | `intent_gate.py request/host` | 0 | 人类审批请求；宿主探测 zcode/host-popup；run 可批，labels/scoring/final 受阻 |
| `eval/intent/runner/identity_verifier.py` + `tests/test_identity_verifier.py` | HMAC/command 身份验证 | 0 | 8 项测试；失败关闭、防重放；现有决定 identity_verified=false |
| `gate/decisions.json` + `gate-status.json` | `intent_gate.py decide/status` | — | 已记录 run approve（06:36:13Z）与 labels approve（06:37:49Z），reviewer=蒙家乐 |
| `review/label-review.json` + `import-labels-applied.json` | 人工逐条审核 → `import-labels --apply` | 0 | holdout 9/9 标签 approved；dev 仍 draft |
| `score-full-rubric-approved.{json,md}` | 标签批准后重跑评分 | **2** | NOT EVALUATED；labels APPROVED；仍缺独立评分 |
| `status-after-labels.{json,md}` | 标签批准后状态 | **2** | RUN_COMPLETE / LABELS_APPROVED / SCORING_PARTIAL / INDEPENDENT_SCORING_NOT_VERIFIED / isolation VERIFIED / overall NOT EVALUATED |
| `gate-after-labels/gate-request.{json,md}` | 人工审批请求（更新后） | 0 | 仅 scoring/final 仍阻塞；labels 已批准 |
| `review/human-scores.json` | 人工盲评填写 | — | 9/9 PASS（scorer=蒙家乐） |
| `review/imported-scores/` | `import-scores` 解盲 | 0 | 9/9 覆盖；与标签派生 rubric 9 条分歧 |
| `score-final-human.{json,md}` | 人工评分卡最终评分 | 0 | EVALUATED / PASS（试点 9 条） |
| `status-final.{json,md}` | 最终状态 | 0 | RUN_COMPLETE / LABELS_APPROVED / SCORING_COMPLETE / independence VERIFIED / isolation VERIFIED / EVALUATED |
| `gate-final/` | `intent_gate.py` scoring+final | 0 | scoring 06:42:43Z、final 06:43:05Z 均由蒙家乐批准 |

重新生成：

```bash
cd <repo>
python3 -m unittest tests.test_intent_eval_v2 tests.test_intent_review tests.test_intent_sandbox tests.test_zcode_adapter tests.test_intent_gate > docs/testing/evidence/intent-eval-hardening/unittest-intent.log 2>&1
python3 -m unittest discover -s tests -p 'test_*.py' > docs/testing/evidence/intent-eval-hardening/unittest-all.log 2>&1
python3 scripts/verify.py selftest > docs/testing/evidence/intent-eval-hardening/verify-selftest.log 2>&1
python3 scripts/ext_selftest.py > docs/testing/evidence/intent-eval-hardening/ext-selftest.log 2>&1
python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v2 > docs/testing/evidence/intent-eval-hardening/dataset-v2-check.log 2>&1
python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v3 > docs/testing/evidence/intent-eval-hardening/dataset-v3-check.log 2>&1
python3 eval/intent/runner/run_blind.py --dataset-dir eval/intent/datasets/intent-v3 --split holdout --probe > docs/testing/evidence/intent-eval-hardening/isolation-probe.json 2>&1
python3 scripts/verify.py all > docs/testing/evidence/intent-eval-hardening/verify-all.log 2>&1
python3 eval/intent/runner/intent_status.py --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-sandbox-full \
  --score-report docs/testing/evidence/intent-eval-hardening/score-full-rubric.json \
  --out-json docs/testing/evidence/intent-eval-hardening/status-full-run.json \
  --out-md docs/testing/evidence/intent-eval-hardening/status-full-run.md
python3 eval/intent/runner/zcode_sandbox.py check --root /Users/Shared/intent-sandbox \
  --label "$(pwd)/eval/intent/datasets/intent-v3/holdout/labels.json" \
  > docs/testing/evidence/intent-eval-hardening/sandbox-check.json 2>&1
python3 eval/intent/runner/intent_review.py label-packet --dataset-dir eval/intent/datasets/intent-v3 \
  --split holdout --out docs/testing/evidence/intent-eval-hardening/review/label-packet
python3 eval/intent/runner/intent_review.py scoring-packet --dataset-dir eval/intent/datasets/intent-v3 \
  --split holdout --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-sandbox-full \
  --out docs/testing/evidence/intent-eval-hardening/review/scoring-packet \
  --mapping-out docs/testing/evidence/intent-eval-hardening/review/scoring-packet-owner.json --seed 20261125
python3 eval/intent/runner/intent_gate.py request --dataset-dir eval/intent/datasets/intent-v3 \
  --split holdout --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-sandbox-full \
  --score-report docs/testing/evidence/intent-eval-hardening/score-full-rubric.json \
  --out docs/testing/evidence/intent-eval-hardening/gate
# 由人类执行（示例；不要用 runner 身份）：
# python3 eval/intent/runner/intent_gate.py decide --request .../gate-request.json \
#   --gate run --decision approve --reviewer '<human-id>' --reason '<why>' --out .../gate
python3 eval/intent/runner/zcode_model_adapter.py --info > docs/testing/evidence/intent-eval-hardening/zcode-adapter-info.json 2>&1

# 真实运行（需要本机已配置 ZCode provider；会消耗少量 API 额度）
INTENT_MODEL_CMD="python3 $(pwd)/eval/intent/runner/zcode_model_adapter.py" \
INTENT_MODEL_NAME='deepseek-flash' INTENT_RUN_BY='zcode-agent (session 2026-11-25)' \
INTENT_MODEL_MAX_TOKENS=8000 INTENT_MODEL_TIMEOUT=180 \
python3 eval/intent/runner/run_blind.py \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout --case H01 \
  --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-deepseek \
  > docs/testing/evidence/intent-eval-hardening/zcode-run.log 2>&1

python3 eval/intent/runner/intent_score.py score \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-deepseek \
  --independence docs/testing/evidence/intent-eval-hardening/independence-zcode-deepseek.json \
  --out-json docs/testing/evidence/intent-eval-hardening/score-report.json \
  --out-md docs/testing/evidence/intent-eval-hardening/score-report.md \
  > docs/testing/evidence/intent-eval-hardening/score.stdout.json 2> docs/testing/evidence/intent-eval-hardening/score.stderr.log
```

注意：本目录包含 **H01–H09 全量真实运行**（deepseek-flash，macOS sandbox-exec，隔离 VERIFIED）、
holdout 标签人工批准（9/9）、人工盲评（9/9 PASS）与 final 批准（2026-11-25T06:43:05Z）。
结论为 **EVALUATED / PASS，仅限 9 条 holdout 试点**；但与标签派生 rubric 有 **9 条分歧**
（H04 未直接回答却判 PASS），且标签审核与评分同一人、无第二评审人。**不声称版本提升**。
