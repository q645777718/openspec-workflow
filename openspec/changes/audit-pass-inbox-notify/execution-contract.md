# Execution Contract: audit-pass-inbox-notify

**Change**: `audit-pass-inbox-notify`  
**Status**: docs-review  
**Owner**: （目标仓）backend；本轮文档主责 SDD 主 Agent  
**HITL**：等你审人读文档后再决定是否开实现  

## 0. 切片说明

- **本仓库**：仅文档；无 FE/BE 实现票执行。  
- **W0**：跨 seam → 实现轮 L3；本轮 N/A（无运行时）。  
- **闭环门闩**：实现轮必填；本轮 hop 表头占位。  
- **测试一体化 / 发布**：N/A（未声明发版、无本仓实现）。

## 文档轮

- **Title**: Phase 0–1 人读文档包  
- **Status**: done（待你审核）  
- **落地**：本 change 目录下 md  
- **Acceptance**: `verify.py human-brief` PASS；你认为「格式上能基本读懂」

## 实现轮（目标业务仓 · 未派发）

| Ticket | Title | Blocked by |
|--------|-------|------------|
| T01 | AuditPassed + 幂等 | — |
| T02 | 编排→站内信 | T01 |
| T03 | 样本 + hop WIRED | T02 |
