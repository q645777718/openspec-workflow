# Design: clarify-dispatch-parity

## 0. 设计会话

| 步 | 状态 | 备注 |
|----|------|------|
| S1 范围 | human-ok | proposal 范围表 X1–X5；X6 范围外 |
| S2 候选 | human-ok | 见下方候选方案 |
| S3 契约 | human-ok | 沿用 DecisionStore / flow_gate；无新对外 API |
| S4 风险 | human-ok | 假绿口、夹具非弹窗 |
| S5 出口 | human-ok | VM/DoD + 成功链证据 |

## 候选方案与取舍

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 扩展既有 consistency + flow_gate | 最小改动、复用 DecisionStore | 与现门禁同构 | 夹具需补齐 codebase-aware 前置 | 高 | 采纳 | 门禁语义变更时重评 |
| B 新建第二套状态存储 | 隔离清晰 | 与台账双源冲突 | 低 | 否决：禁止第二状态源 | 规则层授权另建时 |
| C 关闭 codebase-aware 跑通链 | 夹具更简单 | 削弱强制能力 | 中 | 否决：不得为假绿降门禁 | 永不 |

## 质量属性 / QAS

| ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|----|------|------|------|------|---------------|
| QAS-1 | 正式 Phase3 implement 在门禁齐备夹具上触发 | 入口返回成功 | rc=0 且 load-phase-3 action=implement | flow_gate phase --profile slim --action implement | `python3 scripts/clarify_parity_accept.py` 断言 formal_phase3_rc==0 |
| QAS-2 | 未补齐基线/复用/索引时调用同一入口 | 入口拒绝 | rc≠0 | 既有 requirement_hardening + codebase_aware | accept 脚本对 unprepared change 断言 nonzero |
| QAS-3 | 集合 boundary 缺 members | 票验收失败 | ticket-accept 非零 / --strict FAIL | selective inheritance | `python3 -m unittest tests.test_clarify_dispatch_parity` |

## 3′. 机制如何支撑（业务落地支撑）

| 业务结果 | 机制 | 证据 |
|----------|------|------|
| 集合不可空绕 | selective inheritance 分判缺字段/空集/漂移 | V-R1-*; 专项测试 |
| 单票隔离 | ticket_id 过滤产物集 | V-R2-1 |
| PASS 诚实 | 标记文件每次覆写 | V-R3-1 |
| 正式入口成功 | 公共 phase+action 路径 + 夹具前置齐备 | V-R4-1；formal-success-chain |

## Seam

本 change 不新增模块边界变更；改动落在决策一致性核对与 flow_gate 票验收/规则组包路径。结构影响面 N/A：理由=未触及公共接口边界变更，亦未引入中间件或部署拓扑变更。

## W0 — Walking Skeleton

W0 N/A — 无跨进程/新基础设施；本 change 为仓内脚本与门禁语义收口，可行性由专项单测与 accept 夹具自证。

## 架构加深（DEEPENING）

DEEPENING N/A — 未引入难回退架构面；沿用既有 DecisionStore / flow_gate，无模块加深义务。触发条件：下次改动引入新 seam 或基础设施时强制打开 DEEPENING.md。
