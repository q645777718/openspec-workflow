# Independent Acceptance #1（fresh-context 子代理）

**结论**：FAIL — not release-ready（审计时）。
**上下文**：全新子代理，不继承开发会话；只读审计，未改代码。

## 主要发现

| 级别 | 发现 | 处理 |
|------|------|------|
| P1 | 伪造 L3：`--source terminal` 无 challenge、非 TTY 也通过；`--identity-verified` 纯自述也通过 | 已修：L3 强制 challenge；terminal 要求真实 TTY；`--identity-verified` 必须 token+verifier；host 来源要求 host-session |
| P1 | 变更自身门禁未通过：G0–G5 blocked、QC/Review return、G3 漂移 | G3 已刷新并通过；G0–G5 仍为 blocked（不伪造 pass）；QC/Review 仍为独立验收缺口 |
| P2 | ZCode 真实 UI 仅有自述 JSON | 已补 AskUserQuestion 转录（`zcode-real-ui/askuserquestion-transcript.md`），并保留“非密码学收据”说明 |
| P2 | 证据计数/跳过原因/宿主矩阵矛盾 | 已修正为 340 tests、skipped=5（3 真实模型 + 2 Docker）、ZCode 真实 UI PASS |
| P2 | ATK-09 删除 `decision_types` 可绕过 | 已实现 requirements ledger 并加测试 `test_decision_types_cannot_be_dropped` |
| P3 | `--identity-verified` 无验证 | 已改为必须 token+verifier；自述直接拒绝 |
| P3 | 证据存储未签名 | 声明为 HMAC 可选；真实 UI 证据为哈希链，非签名 |

## 已确认的越界缺陷（未修，属另一任务）

- BUG-01：CostLedger 允许 committed cost > budget cost（`verify()` 仍 True）。
- BUG-02：`workflow_ctl verify --run-dir /tmp/nonexistent-audit-run` 返回 verified=true。

## 审计执行的命令

- `python3 -m unittest tests.test_unified_decision tests.test_decision_wiring -q` → OK
- `python3 -m unittest discover -s tests -p 'test_*.py' -q` → 338 OK（审计时）
- `node --test protocol.test.mjs worker.test.mjs` → 25 pass
- `python3 scripts/verify.py all --json` → 审计时 workpad FAIL（G3 drift）
- BUG-01/02 复现 → 均 CONFIRMED

> 第一轮结论保留为历史证据；修复后的第二轮独立验收见 `independent-acceptance-2.md`。
