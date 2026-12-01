# Requirements Decomposition: a09-audit-closure-and-review-delegation

> 需求口径与签名基线一致：签名需求 = REQ-1、REQ-2；其余为衍生验证项（支撑）。

## 业务落地映射

| ID | 业务结果 | 机制 | 验收 | 绑定 REQ |
|----|----------|------|------|----------|
| BR-1 | A09 证据可审计 | decision resign + challenge | A09-1 / A09-2 | REQ-1 |
| BR-2 | A09 归档可复跑 | verify.py archive | A09-3 | REQ-2 |
| BR-3 | 无记忆审核可授权 | L3 decision + report fields | A09-4 | REQ-1（衍生） |
| BR-4 | 旧证据与新基线可共存且可对账 | overlay / supersession（旧文件不改，标历史） | A09-5 | REQ-2（衍生） |

## 跨能力业务交互

| ID | WHEN | THEN |
|----|------|------|
| IX1 | 审核者无法开新会话 | 用户弹窗批准无记忆子代理（L3） |
| IX2 | 旧快照与签名基线冲突 | overlay 标历史，不改旧文件；哈希对账 |
