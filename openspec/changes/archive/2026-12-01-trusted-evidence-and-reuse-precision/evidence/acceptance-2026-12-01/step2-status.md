# FH07 / FH11 / FH12 / FH09 / A01–A12 / sandbox 证据层裁决

## FH07 真实 L2/L3 人工决策

- **机制层**：`python3 -m unittest tests.test_unified_decision` → **Ran 45 / OK / exit 0**（`fh07-decision-mechanism.txt`；popup-fix 后新增 4 项 NEEDS_DECISION/present 测试）。覆盖：L3 必须 challenge、agent-mediated 不能批准 L3、hash 绑定、reject 必填理由、过期/哈希漂移拒绝、批准不跨 task。
- **真实用户层（已补）**：`decision_ctl request` 生成 `dec-1759baa6fe614e6a`（L3 `requirement_scope`，run=acceptance-2026-12-01，input_hash=734b6b57…，gate_hash=d5240269…），通过 ZCode `AskUserQuestion` 由用户选择“接受：代码层 PASS，证据层 NE，不归档”；`decision_ctl respond --source native-tool --adapter zcode --challenge 9ac2… --host-session zcode:local-1:3.9.1:51d542b3` 记录为 **APPROVED**（`fh07-fh11-real-popup.txt`）。`record_sha256=03f4a70e…`，`identity_verified=false`（native-tool 只证明宿主通道，不证明密码学身份）。
- **反向校验**：同 decision 重放 → `REJECTED: decision already approved`；换 `--run-id other-run` → `REJECTED`；错误 challenge → `REJECTED: challenge mismatch`（`fh07-negative-binding.txt`）。过期/哈希漂移由 `tests.test_unified_decision` 覆盖。
- **裁决**：机制 **PASS**；真实 L3 验收范围决策 **PASS**。HMAC 信任边界如实披露：reviewer 为自述，identity_verified=false。

## FH09 真实用户 A–I 访谈

- 命令：`python3 scripts/req_ctl.py status --change ...` → `baseline: None`，`problems: ['no confirmed requirement baseline']`，**exit 2**（`fh09-req-status.txt`）。
- 未进行 A–I 多轮访谈，未伪造 `requirement_scope` 批准，未创建签名 baseline。
- **裁决**：**NOT_EVALUATED**。补齐条件见 `fh09-user-interview-status.md`。本次 L3 决策是验收范围确认，不是 A–I 访谈，不能替代 req_ctl baseline。

## FH11 全宿主人工决策

- 命令：`python3 scripts/decision_ctl.py probe --json` → ZCode H3（`AskUserQuestion`），适配器已注册（`fh11-host-probe.txt`）。
- **ZCode 真实响应（已补）**：同一个 `dec-1759…` L3 决策通过 ZCode 原生弹窗取得用户选择并记录为 APPROVED（`fh07-fh11-real-popup.txt`），capability=H3、adapter=zcode、challenge 已回显。
- 多宿主（Cursor/Claude Code/Codex/Cline）按用户明确排除本轮不做，未执行；不把 ZCode 单宿主证据推广为多宿主通过。
- **裁决**：ZCode 能力探测 + 真实弹窗响应 **PASS（单宿主）**；多宿主 **NOT_EVALUATED**。

## FH12 故障恢复

- 已执行：`python3 -m unittest tests.test_fault_injection.ResumeTests.test_os_sigkill_after_candidate_then_resume_without_model` → **Ran 1 / OK / exit 0**（`fh12-sigkill.txt`；历史原始输出 `fh12-os-kill.txt`）。
- 未执行：断电、文件系统损坏、多进程并发恢复、跨机重启。
- **裁决**：单进程 kill -9 **PASS**；其余场景 **NOT_EVALUATED**（做到哪项才 PASS 哪项）。

## A01–A12 原始条款

- 检查：`docs/ext/cline-runtime.md` 只有 §8 的**派生对照表**；仓库内无 A01–A12 原文/冻结哈希/书面授权（`a01-a12-check.txt`、`a01-a12-source-status.md`）。
- **裁决**：整列 **NOT_EVALUATED**；禁止用派生表冒充原文。

## macOS sandbox-exec 真实隔离

- 命令：`python3 -m unittest tests.test_intent_sandbox.SandboxExecTest -v` → **Ran 4 / OK / skipped=1 / exit 0**（`macos-sandbox-enforcement.txt`）。
- 真实 `probe_isolation` 未达 `VERIFIED`（sandboxed Python 无法 import `encodings`），测试 skip 并标 `NOT_EVALUATED`。
- **裁决**：**NOT_EVALUATED**；本机未达真实 enforcement，不写 PASS，不用 mock 冒充。
