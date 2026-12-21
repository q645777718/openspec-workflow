# 固定斜杠技能（Pinned Slash Skills）

> 像 gstack 一样：**安装到 Agent 工具后必须始终可见**的 User-invoked 斜杠入口。  
> 机器可读清单权威落点 = [`scripts/invariants.json`](../scripts/invariants.json) 的 `pinned_slash_skills`。  
> 本文件给人读；改清单时两边同步。

## 必装（安装脚本强制挂载）

| 斜杠 | 技能目录 | 源路径 | 用途 |
|------|----------|--------|------|
| `/sdd` | `sdd` | `runtime-skills/sdd/` | 主入口（唯一前台） |
| `/workflow-conductor` | `workflow-conductor` | `runtime-skills/workflow-conductor/` | 主入口别名（**已废弃**：仅转发 `/sdd`） |
| `/cross-capability-probe` | `cross-capability-probe` | `.opencode/skills/cross-capability-probe/` | Phase 0 跨能力 WHEN→THEN |
| `/business-closed-loop-check` | `business-closed-loop-check` | `.opencode/skills/business-closed-loop-check/` | Phase 3 闭环 hop 取证 |

**纪律**：

1. 上述技能 `SKILL.md` **必须**含 `disable-model-invocation: true`（否则不会稳定出现在斜杠菜单）。
2. 从本仓库拉到 Cursor / ZCode（或其它 Agent 技能根）时，**必须**跑 [`scripts/install-agent-runtime.sh`](../scripts/install-agent-runtime.sh)；禁止只拷规则集而漏挂固定斜杠。
3. 本清单**不**计入 AGENTS「33 个技能」口径中的流水线技能数；`sdd` / `workflow-conductor` 是**运行时前台适配器**，流水线技能仍只计 `.opencode/skills/`。`tdd-readability` 为本仓 companion，**故意不入**本 pinned 清单。
4. SCNet 客户端（计算服务）技能根 = `~/.sclaw/agent/skills`：跑 `--host sclaw`。该宿主把
   `disable-model-invocation: true` 理解为「对模型隐藏」，故安装副本会被**摘除**该标记
   （仅副本；仓库源与 Cursor/ZCode 安装不受影响，纪律 1 仍成立）。

## 安装后自检

```bash
./scripts/install-agent-runtime.sh
python3 scripts/verify.py pinned-skills
```

在 Cursor / ZCode 输入 `/`，应能看到上表四个斜杠（若菜单未刷新，重载窗口）。
