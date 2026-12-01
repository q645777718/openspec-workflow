# FH11 全宿主人工决策接线状态：PARTIAL / NOT_EVALUATED

**Base revision**: `e168234`
**Status**: ZCode 能力探测 PASS；真实弹窗与其它宿主 **NOT_EVALUATED**

## 1. 实测

命令：`python3 scripts/decision_ctl.py probe --json`（原始输出 `evidence/host-probe.json`）

| host | 探测等级 | 置信度 | 结论 |
|------|----------|--------|------|
| zcode | H3 | high | 当前会话检测到 ZCode 结构化提问工具（`AskUserQuestion`） |
| cursor | H1 | medium | 适配器存在；未安装/未实测 |
| claude-code | H1 | medium | 适配器存在；未安装/未实测 |
| codex | H1 | medium | 适配器存在；未安装/未实测 |
| cline | H2 | medium | 适配器存在；未安装/未实测 |
| terminal / generic / ci / 其它 | H0 | medium | 无原生交互通道 |

ZCode 适配器单测：`python -m unittest tests.test_zcode_adapter` → `Ran 6 / OK`（`evidence/fh11-zcode-adapter.txt`）。

## 2. 为什么不是全量 PASS

- `probe` 只证明**能力探测与适配器注册**，不证明真实用户点击了弹窗；
- 本轮没有触发真实 ZCode 弹窗并取得用户响应（不伪造宿主证据）；
- Cursor / Claude Code / Codex / Cline 未安装或未在本机运行，无法验证“可发现、可发起、可恢复、真实响应”。

## 3. 补齐条件

| 宿主 | 所需环境 | 验收动作 |
|------|----------|----------|
| ZCode | 当前宿主 | 发起真实 `AskUserQuestion`，记录请求/响应/恢复 |
| Cursor | Cursor 安装 + 项目规则 | 触发 gate-request，真实用户批准/拒绝 |
| Claude Code | Claude Code 安装 | 同上（fallback chat/CLI） |
| Codex | Codex 安装 | 同上 |
| Cline | Cline 安装 + SDK 依赖 | 同上（H2） |

在真实响应证据产生前，FH11 整体保持 **NOT_EVALUATED**；ZCode 仅记“能力探测通过”。

## 4. 2026-12-01 补充：ZCode 真实弹窗

- 决策：`dec-1759baa6fe614e6a`（L3 `requirement_scope`，run=acceptance-2026-12-01）
- 通道：ZCode `AskUserQuestion`（native-tool / H3 / adapter=zcode；challenge 已回显）
- 结果：用户选择“接受：代码层 PASS，证据层 NE，不归档”，`decision_ctl` 记录 **APPROVED**；`identity_verified=false`（宿主通道不等于密码学身份）
- 反向：重放/跨 Run/错误 challenge 均 `REJECTED`；详见 `acceptance-2026-12-01/fh07-fh11-real-popup.txt` 与 `fh07-negative-binding.txt`
- 结论：**ZCode 单宿主真实弹窗 PASS**；Cursor/Claude Code/Codex/Cline 仍为 **NOT_EVALUATED**，不推广。
