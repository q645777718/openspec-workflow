# Assumptions: clarify-dispatch-parity

| id | 假设 | 依据 | 影响 | 验证 | Owner | 状态 | 到期 |
|---|---|---|---|---|---|---|---|
| A1 | 串行票的「正式派发」= `flow_gate phase --profile slim --action implement`，不等同于 task-graph 并发派发 | 规则层串行派发铁律 + `/sdd` SKILL 接线 | 成功链断言目标 | `runtime-skills/sdd/SKILL.md` 含 `--profile slim`；专项用例断言 phase rc | engineering-software-architect | validated | 2026-12-10 |
| A2 | 夹具 terminal-harness 应答足以证明公共入口机械链；不代替原生弹窗 | 用户定案：真实弹窗未验证 | 证据须标注来源 | `evidence/formal-success-chain.json` 字段 `fixture_answer_source` / `real_host` | product-manager | validated | 2026-12-10 |
