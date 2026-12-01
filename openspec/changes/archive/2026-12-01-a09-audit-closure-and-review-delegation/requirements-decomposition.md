# Requirements Decomposition: a09-audit-closure-and-review-delegation

## 业务落地映射

| ID | 业务结果 | 机制 | 验收 |
|----|----------|------|------|
| BR-1 | A09 证据可审计 | decision resign + challenge | A09-1/2 |
| BR-2 | A09 归档可复跑 | verify.py archive | A09-3 |
| BR-3 | 无记忆审核可授权 | L3 decision + report fields | A09-4 |

## 跨能力业务交互

| ID | WHEN | THEN |
|----|------|------|
| IX1 | 审核者无法开新会话 | 用户弹窗批准无记忆子代理 |
| IX2 | 旧快照与签名基线冲突 | overlay 标历史，不改旧文件 |
