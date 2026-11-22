# Tasks: intent-adaptive-intake

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 本轮要交付 | 自适应 clarify 画像 + REQ 追溯 + verify intake/trace + A-T00 + 接线/样例 |
| 票数 / 主路径 | 6 张；T00→T01→T02→T03→T04→T05 |
| 明确不做 | fatal 新 gate-id；Change B/C；第三方依赖；未授权副本同步 |

## 任务清单

- [x] T00 A-T00：报告模板字段可解析 + seed 进度计数脚手架
- [x] T01 模板：clarify 画像/适用性/DoR；requirement-trace；AS 的 REQ 映射节
- [x] T02 实现 `check_intake` / `check_trace` 与 `--strict` / ADVISORY_CHECKS
- [x] T03 接线 WORKFLOW 命令表与检查项、AGENTS advisory、config G2/G3、ALL_CHECKS
- [x] T04 order-export 等样例 + selftest（含 soft/strict）
- [x] T05 evidence 矩阵/probe/G3 trace；selftest/all/strict/json 实跑 FAIL=0（无管道）
