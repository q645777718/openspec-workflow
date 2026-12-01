# FH09 主动需求访谈（A–I）状态：NOT_EVALUATED

**Base revision**: `e168234`
**Status**: NOT_EVALUATED（不是 PASS）
**Raw status**: `evidence/fh09-interview-status.txt`（`req_ctl status` exit 2：`no confirmed requirement baseline`）

## 1. 为什么是 NE

FH09 的验收对象是**真实用户参与的多轮 A–I 访谈**：目标识别、项目认知、既有业务探索、缺口与隐含需求发现、跨业务联动、按用户回答继续追问、共同理解确认。

本轮没有任何真实用户交互：
- 没有宿主弹窗或终端问答的真实用户回答；
- 没有把代理自己生成的问题/回答当作“用户确认”；
- `req_ctl status` 显示 requirements store 无基线（exit 2），说明访谈未完成到 confirmed。

## 2. 已独立完成的部分（不等于 FH09 通过）

| 项 | 证据 | 性质 |
|----|------|------|
| 状态机可初始化 | `req_ctl init` → `state=exploring` | 工具可用性 |
| 问题分类/假设/需求/评审命令存在 | `scripts/req_ctl.py --help` | 工具可用性 |
| 项目认知可加载 | `req_ctl context --target .` → fingerprint + CodeGraph hits | 项目事实 |
| 澄清文档与意图卡 | `clarify.md` §0″/§1′ | 文档 |

这些只证明“访谈机制可用”，不证明“真实用户访谈已发生”。

## 3. 补齐条件

| 条件 | 具体动作 |
|------|----------|
| 真实用户 | 由人类参与者通过宿主原生交互（ZCode 弹窗或终端问答）回答 A–I 场景 |
| 多轮追问 | 每轮记录问题、选项、用户选择/接受推荐、后续追问 |
| 基线批准 | 真实用户批准 `requirement_scope` 决策；不得用 `agent-mediated` 或 harness 替代 |
| 证据 | `req_ctl` 状态为 `confirmed`、签名 baseline、决策库 approved 记录 |

在满足上述条件前，FH09 保持 **NOT_EVALUATED**，不得转 PASS。
