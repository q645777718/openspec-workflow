# 人读摘要: cursor-sdd-e2e-dogfood

> **受众**：人类审阅者。  
> **权威**：行为与验收以 `specs/`、`execution-contract`、门禁为准；本文只做人读扫读。

## 一句话问题

能否在 Cursor 上把 SDD 流水线真实跑到归档，并留下可复跑证据？

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 完整 G0→G5 | 只到 G2/G3 证明不了全链 |
| D2 | 不改主线；洞则另开 change | 狗粮与修洞解耦 |
| D3 | G3=复跑既有脚本 | 避免扩业务/扩代码 |
| D4 | Phase3 前强制 H1 决策 | 验证未批不得推进 |

## 不做

- 业务功能
- 主线实现修复（本轮）
- ZCode H3 弹窗验收
- quarantine 三载体补正式归档
- 新增可执行代码

## 验收一句话

workpad 上 G0–G5 均为 pass 且 verified=true，证据目录含命令+输出，并有 Phase3 前 H1 决策批准记录。

## 任务依赖概览

```text
T-design → T-qc → T-h1 → T-replay-evidence → T-review → T-archive
```

> 细节以后续 `execution-contract.md` / `tasks.md` 为准（S5）。
