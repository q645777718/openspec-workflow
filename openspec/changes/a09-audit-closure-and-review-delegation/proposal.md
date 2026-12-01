# Proposal: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**范围权威**: Phase 0 对齐记录 + `docs/ext/cline-runtime.md` §8 A09/A12
**前置**: 旧归档 change `2026-12-01-trusted-evidence-and-reuse-precision`（只读）

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 问题 | A09 审计/评审仍 NE：决策库未签名、证据矛盾、身份未验证、归档校验不覆盖 |
| 交付 | 决策库签名迁移、归档校验入口、无记忆子代理 L3 授权、A09 证据对账 |
| 不做 | 不修改旧归档 evidence；不伪造全新宿主会话；不做 IoT |
| 人读 brief | `human-brief.md` |

## 1. Problem Statement

A09 的审计/评审无法成立：旧 decision store 未签名；旧快照与签名需求基线矛盾；归档 change 不在 `verify.py all` 覆盖内；无法开新会话时缺少正式的无记忆子代理授权。

## 2. Proposed Solution

实现 `decision_ctl resign`、challenge 持久化、`verify.py archive`、`independent_review_delegation` L3 决策类型与报告字段；在 carrier change 中建立 A09 supersession overlay 和独立复核证据。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 |
|------|----------|------|------|--------|------|
| A 重建全部决策 | 可信 | 签名从头可证 | 需重新审批 13 条 | 低 | 否决：成本高且会重写历史 |
| B 迁移重签 + overlay | 最小改动 | 保留历史、可复算 | 需要外部 key 与对账 | 中 | 采纳 |

## 4. Impact Analysis

- 模块：`scripts/wf/decision/*`、`scripts/decision_ctl.py`、`scripts/verify.py`、模板与文档。
- 上游/下游：旧归档只读；carrier change 新增证据。
- 安全保障：签名/challenge/身份验证均为 fail-closed。
