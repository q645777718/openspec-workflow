# 宿主能力调研矩阵

探测时间：2026-11-30T06:49:37Z；探测环境：当前仓库会话（detected host=zcode，capability=H3）。

> 纪律：没有安装/无法操作界面的宿主一律 NOT_EVALUATED；不得用一个宿主的真实结果证明另一个宿主。

| 宿主 | 实际版本 | 官方/可用接口 | 探测等级 | 探测证据 | 适配器源码 | 原生弹窗证据 | 真实用户响应 | 阻塞/恢复证据 | 正/反向测试 | 降级 | 结论 |
|------|----------|----------------|----------|----------|------------|--------------|--------------|----------------|-------------|------|------|
| ZCode | 3.8.1（build 99f955e2） | 结构化提问工具（宿主模型调用） | H3 | H3 / AskUserQuestion | scripts/wf/decision/adapters/zcode.py | PASS（2026-11-30 真实 AskUserQuestion；见 evidence/zcode-real-ui/summary.md） | PASS（用户选择：同意；identity_verified=false） | PASS（审批前 exit 2；审批后 exit 0） | PASS（单元/负向） | 无（H3 可用） | 能力探测 PASS；真实 UI PASS |
| Cline | 未安装/未检出 | 追问工具 ask_followup_question | H2 | H2 / ask_followup_question | scripts/wf/decision/adapters/cline.py | NOT_EVALUATED（宿主未安装） | NOT_EVALUATED | deterministic PASS | PASS | H2 不可用 ⇒ H1 | NOT_EVALUATED |
| Cursor | Cursor.app 3.27.12（已安装；无 CLI/无法操作界面） | 结构化聊天（无模型可调用提问工具） | H1 | H1 / — | scripts/wf/decision/adapters/cursor.py | 不适用（无原生弹窗工具） | NOT_EVALUATED | deterministic PASS | PASS | H1 | 能力探测 PASS；真实 UI 未验证 |
| Claude Code | 未安装/未检出 | 结构化聊天 | H1 | H1 / — | scripts/wf/decision/adapters/claude_code.py | 不适用 | NOT_EVALUATED | deterministic PASS | PASS | H1 | 能力探测 PASS；真实 UI 未验证 |
| OpenAI Codex | 未安装/未检出 | 结构化聊天 | H1 | H1 / — | scripts/wf/decision/adapters/codex.py | 不适用 | NOT_EVALUATED | deterministic PASS | PASS | H1 | 能力探测 PASS；真实 UI 未验证 |
| Terminal | 本机非交互（stdin 非 TTY） | 终端确认 | H1（TTY）/ H0（非 TTY） | H0 / — | scripts/wf/decision/adapters/terminal.py | 不适用 | deterministic PASS（source=terminal） | deterministic PASS | PASS | H0 时阻塞 | 能力探测 PASS；真实 TTY 未验证 |
| CI | 无人类通道 | 无 | H0 | H0 / — | scripts/wf/decision/adapters/terminal.py（CIAdapter） | 不适用 | NOT_EVALUATED | deterministic PASS（H0 阻塞） | PASS | H0 阻塞 | PASS（必须阻塞） |
| Roo Code | 未安装/未检出 | 结构化聊天（通用扩展） | H0（本机；有 TTY 时 H1） | H0 / — | scripts/wf/decision/adapters/__init__.py（StructuredChatAdapter） | 不适用 | NOT_EVALUATED | deterministic PASS | PASS | H1 | NOT_EVALUATED（P1） |
| Windsurf | 未安装/未检出 | 结构化聊天（通用扩展） | H0（本机；有 TTY 时 H1） | H0 / — | scripts/wf/decision/adapters/__init__.py（StructuredChatAdapter） | 不适用 | NOT_EVALUATED | deterministic PASS | PASS | H1 | NOT_EVALUATED（P1） |
| GitHub Copilot | 未安装/未检出 | 结构化聊天（通用扩展） | H0（本机；有 TTY 时 H1） | H0 / — | scripts/wf/decision/adapters/__init__.py（StructuredChatAdapter） | 不适用 | NOT_EVALUATED | deterministic PASS | PASS | H1 | NOT_EVALUATED（P1） |
| Gemini CLI | 未安装/未检出 | 结构化聊天（通用扩展） | H0（本机；有 TTY 时 H1） | H0 / — | scripts/wf/decision/adapters/__init__.py（StructuredChatAdapter） | 不适用 | NOT_EVALUATED | deterministic PASS | PASS | H1 | NOT_EVALUATED（P1） |
| OpenCode | 未安装/未检出 | 结构化聊天（通用扩展） | H0（本机；有 TTY 时 H1） | H0 / — | scripts/wf/decision/adapters/__init__.py（StructuredChatAdapter） | 不适用 | NOT_EVALUATED | deterministic PASS | PASS | H1 | NOT_EVALUATED（P1） |

## 探测原始输出

```json
{
  "zcode": {
    "host": "zcode",
    "level": "H3",
    "confidence": "medium",
    "adapter": "zcode",
    "native_tool": "AskUserQuestion",
    "invocation": "host-model",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "host exposes a structured question tool to the host model"
    ],
    "probed_at": "2026-11-30T06:49:36Z"
  },
  "cursor": {
    "host": "cursor",
    "level": "H1",
    "confidence": "medium",
    "adapter": "cursor",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter cursor probed explicitly; detected zcode"
    ],
    "probed_at": "2026-11-30T06:49:36Z"
  },
  "claude-code": {
    "host": "claude-code",
    "level": "H1",
    "confidence": "medium",
    "adapter": "claude-code",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter claude-code probed explicitly; detected zcode"
    ],
    "probed_at": "2026-11-30T06:49:36Z"
  },
  "codex": {
    "host": "codex",
    "level": "H1",
    "confidence": "medium",
    "adapter": "codex",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter codex probed explicitly; detected zcode"
    ],
    "probed_at": "2026-11-30T06:49:36Z"
  },
  "cline": {
    "host": "cline",
    "level": "H2",
    "confidence": "medium",
    "adapter": "cline",
    "native_tool": "ask_followup_question",
    "invocation": "host-model",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter cline probed explicitly; detected zcode",
      "Cline exposes ask_followup_question to the host model"
    ],
    "probed_at": "2026-11-30T06:49:36Z"
  },
  "terminal": {
    "host": "terminal",
    "level": "H0",
    "confidence": "medium",
    "adapter": "terminal",
    "native_tool": null,
    "invocation": "none",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter terminal probed explicitly; detected zcode",
      "no interactive human channel detected",
      "stdin isatty=False"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  },
  "generic": {
    "host": "generic",
    "level": "H0",
    "confidence": "medium",
    "adapter": "generic",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter generic probed explicitly; detected zcode",
      "no interactive human channel detected"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  },
  "ci": {
    "host": "ci",
    "level": "H0",
    "confidence": "medium",
    "adapter": "ci",
    "native_tool": null,
    "invocation": "none",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter ci probed explicitly; detected zcode",
      "no interactive human channel detected"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  },
  "roo-code": {
    "host": "roo-code",
    "level": "H0",
    "confidence": "medium",
    "adapter": "roo-code",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter roo-code probed explicitly; detected zcode",
      "no interactive human channel detected"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  },
  "windsurf": {
    "host": "windsurf",
    "level": "H0",
    "confidence": "medium",
    "adapter": "windsurf",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter windsurf probed explicitly; detected zcode",
      "no interactive human channel detected"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  },
  "github-copilot": {
    "host": "github-copilot",
    "level": "H0",
    "confidence": "medium",
    "adapter": "github-copilot",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter github-copilot probed explicitly; detected zcode",
      "no interactive human channel detected"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  },
  "gemini-cli": {
    "host": "gemini-cli",
    "level": "H0",
    "confidence": "medium",
    "adapter": "gemini-cli",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter gemini-cli probed explicitly; detected zcode",
      "no interactive human channel detected"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  },
  "opencode": {
    "host": "opencode",
    "level": "H0",
    "confidence": "medium",
    "adapter": "opencode",
    "native_tool": null,
    "invocation": "terminal",
    "version": null,
    "interactive": false,
    "evidence": [
      "ZCode env/process markers",
      "adapter opencode probed explicitly; detected zcode",
      "no interactive human channel detected"
    ],
    "probed_at": "2026-11-30T06:49:37Z"
  }
}
```

## 说明

- ZCode 的 H3 证据来自宿主环境/进程标记与当前会话暴露的结构化提问工具；2026-11-30 已真实调用并完成一次选择（见 evidence/zcode-real-ui/）。
- Cursor / Claude Code / Codex 的公开面没有模型可调用的结构化提问工具，本实现只声称 H1，不虚构工具名。
- Cline 的 ask_followup_question 由宿主模型调用；本机未安装，故 NOT_EVALUATED。
- H0（CI/无 TTY）必须阻塞；已由确定性测试验证。
- ZCode 已补真实 UI 证据；Cursor / Claude Code / Codex / Cline 及 P1 宿主仍为 NOT_EVALUATED，未用一个宿主的结果证明另一个。
- P1 宿主在本机无标记/无 TTY，探测为 H0；接入宿主且具备 TTY/桥时可按 H1 降级。
