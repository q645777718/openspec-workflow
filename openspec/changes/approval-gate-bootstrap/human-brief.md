# 人读摘要: approval-gate-bootstrap

## 一句话问题

新项目第一次跑 `/sdd` 时，系统不知道当前 Agent 工具能不能弹窗审批、也没有记录 reviewer 身份，Agent 仍可能把“填名字”当成人工批准。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 首次启动先 bootstrap，写审批档案 | 让审批通道成为一次性的、可核对的项目配置 |
| D2 | ZCode 用结构化提问弹窗；其他宿主 fallback/blocked | 不假设未验证的弹窗能力 |
| D3 | 默认身份 none，强身份 opt-in | 不把自述名字伪装成认证 |
| D4 | PENDING 不得当 READY | 防止 Agent 自批 |

## 不做

- 不实现原生 OIDC/GitHub 服务端。
- 不自动批准任何门禁。
- 不改写既有 9 条试点结论。

## 验收一句话

首次启动能写出 READY 的审批档案；支持弹窗的宿主完成人工确认与 smoke；不支持的宿主明确 fallback/blocked。

## 任务依赖概览

```text
T01 宿主探测/profile
  ├→ T02 弹窗确认
  ├→ T03 身份验证
  └→ T04 后续 gate 复用
```
