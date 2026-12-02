# Proposal: approval-gate-bootstrap

## 为什么

规则层目前没有“审批通道探测 / 身份确认 / 弹窗验证”的契约。新项目第一次跑 `/sdd` 不会知道宿主是否支持人工审核弹窗，也不会记录 reviewer 身份，Agent 仍可能把“填名字”当成审批。

## 目标

1. 首次 `/sdd` 启动自动执行 `intent_gate.py bootstrap`：探测宿主、写 `.flow/approval-profile.json`。
2. `host=zcode`（且确认支持结构化提问）时，弹窗让人类确认审批通道与 reviewer 身份，并做一次弹窗 smoke。
3. 其他宿主/未知/CI：fallback 或 blocked，不声称弹窗、不自动批准。
4. 身份策略失败关闭：默认 `none` ⇒ `identity_verified=false`；hmac/command/oidc/github 验证通过才 true。
5. 后续 gate 复用 profile；profile 缺失/失效时重新 bootstrap 或 blocked。

## 范围

- 新增 `intent_gate.py bootstrap` 与 `.flow/approval-profile.json` 模板。
- 修改 `AGENTS.md`（决策规则）、`WORKFLOW.md`（Phase 0 Step 0）、`docs/glossary.md`（术语）、模板、`runtime-skills/sdd` 与 `workflow-conductor`（启动调用）。
- 测试：宿主矩阵、bootstrap、弹窗确认、fallback、identity 验证、重放。

## 非目标

- 不实现原生 OIDC/GitHub 服务端；通过 `command` 适配器接入。
- 不自动批准任何门禁；不伪造 reviewer。
- 不改写既有 9 条试点结论。
- 不引入并发/分布式审批。

## 验收

- ZCode 首次启动：profile 写入、弹窗确认、`popup_verified=true`、reviewer 非 runner。
- 非 ZCode：`approval_mode=fallback`，不出现“已弹窗”声明。
- CI：`approval_mode=blocked`，gate 不再继续。
- `--require-verified-identity` 且无有效 token：BLOCKED。
- 全部测试与 selftest 通过；规则层 revision 与运行时副本同步（需用户授权）。
