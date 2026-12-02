# Real Host UI Evidence

生成时间：2026-11-30T07:03:42Z
采集方式：真实 ZCode 桌面会话，经 AskUserQuestion 原生弹窗；非 Mock、非截图拼接。

## ZCode — PASS（真实弹窗 + 真实用户响应）

| 项 | 值 |
|----|----|
| 宿主/版本 | ZCode 3.8.1（build 99f955e2，macOS） |
| 适配器/能力 | `zcode` / H3（AskUserQuestion，host-model 调用） |
| 决策 | `dec-30561c952efc43be` / `release_irreversible` / L3 |
| challenge | `2daac080b728648105a4d5027e149d26` |
| 审批前 | `decision_ctl status` 退出码 **2**，gate_ok=false，pending=1 |
| 原生弹窗 | AskUserQuestion 展示 3 个选项；用户实际选择 **同意（完成 smoke）** |
| 写回 | `respond --action accept --source native-tool --adapter zcode --host-session zcode-3.8.1-99f955e2-local-1` |
| 响应信任 | `host-native`（responder=蒙家乐；identity_verified=false） |
| 审批后 | `decision_ctl status` 退出码 **0**，gate_ok=True，pending=0 |
| 证据存储 | `decision_ctl verify` verified=True，problems=[] |

原始交互转录：`askuserquestion-transcript.md`（宿主工具返回原文）。\n\n原始证据：`01-request.json`（信封）、`02-status-before.json`（阻塞）、`03-response.json`（真实响应）、`04-status-after.json`（放行）、`05-verify.json`、`decisions/`（记录/事件链/收件箱）。

> 说明：本次是**测试决策**，不涉及实际发布；responder 为自述身份，未配置强身份验证，因此 `identity_verified=false`。

## Cursor — NOT_EVALUATED

- 已安装 `Cursor.app`，版本：`3.27.12`。
- 本会话没有 Cursor CLI，也无法从 ZCode 进程操作 Cursor 界面并完成一次选择。
- 因此不声称 Cursor 真实弹窗通过；适配器能力仍为 H1（结构化聊天）。

## Claude Code / OpenAI Codex / Cline — NOT_EVALUATED

- 本机未检测到 `claude` / `codex` / `cline` 可执行文件与对应宿主会话。
- 未安装/无法操作界面 ⇒ 不冒充 PASS；能力矩阵仍按探测结果记录。

## 纪律

- 一个宿主的真实弹窗结果**不能**证明其他宿主已适配。
- 未真实操作界面的宿主一律 NOT_EVALUATED。
