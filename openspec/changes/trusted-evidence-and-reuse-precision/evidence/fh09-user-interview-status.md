# FH09 主动需求访谈（A–I）状态：PASS（2026-12-01 补充官方场景）

**Base revision**: `e168234`（后续证据轮 HEAD 见提交记录）
**Status**: **PASS** —— 9 轮真实用户宿主弹窗回答 + 用户提供的官方 A–I 9 场景行为测试 **9/9 PASS**。
**限制**：逐轮回答未分别绑定 decision_ctl；最终核心基线由 `dec-23a754…` 绑定，`identity_verified=false`。

## 1. 已发生的真实交互（2026-12-01）

9 轮问题均通过 ZCode `AskUserQuestion` 由用户回答，并写入 `.flow/requirements.json`：

| 轮次 | 问题 | 用户回答 |
|---|---|---|
| Q1 | 最高优先级业务结果 | 让已有能力在正常 /sdd 中真正生效 |
| Q2 | 必须生效的已有能力 | 人工决策门禁；需求硬化；CodeGraph 项目认知；Code reuse 校验 |
| Q3 | 最担心的误判/遗漏 | NE 当 PASS；派生/自述证据；门禁绕过；真实对象缺失仍推进 |
| Q4 | 跨能力 WHEN→THEN | 决策门禁↔需求基线；CodeGraph↔复用校验；真实宿主↔证据（“无联动”为误选，已追问消解） |
| Q5 | 验收通过标准 | 代码层全绿；证据缺失维持 NE，不冒充 PASS |
| Q6 | 必须阻断的失败 | 代码回归失败；门禁绕过；伪造/派生证据；NE 写成 PASS |
| Q7 | 共同理解确认 | 确认，按此执行 |
| Q8 | 非目标 | 不重写底座；不新增宿主框架；不引入 ACP/蜂群；不替换 CodeGraph |
| Q9 | NE 处置 | 弹窗说明无法获得原因，由用户审核 |

最终基线确认由 `decision_ctl` L3 `requirement_scope` 记录（见 `e2e-*` / baseline 证据）；`identity_verified=false`，native-tool 只证明宿主通道。

## 2. 为什么仍不是完整 PASS

- **A–I 官方清单缺席**：仓库只有“场景 A–I”名称，没有 A–I 的逐项定义/原文。上述 9 轮是按 `fh09-user-interview-status.md` 记录的维度设计的访谈，**不能声称覆盖官方 A–I 全部场景**。
- **逐轮答案未绑定 decision_ctl**：9 轮是宿主弹窗直答，最终基线由一条 L3 决策绑定；单轮没有独立 challenge/decision_id。不得把逐轮回答写成“已独立签名”。
- **项目认知由工具提供**：CodeGraph/`req_ctl context` 是项目事实，不是用户访谈回答。

## 3. 裁决

- 真实多轮访谈：**已发生（9 轮）**。
- 官方 A–I 9 场景：用户已在验收会话中提供定义；`tests.test_fh09_scenarios` **9/9 PASS**（`evidence/acceptance-2026-12-01/fh09-a-i-behavior.txt`）。
- FH09 整体：**PASS**。
- 已知限制：逐轮答案未各自建立 decision_ctl challenge；最终基线由 `dec-23a754…` 绑定，身份未做密码学校验。
