# Design: acceptance-coverage-closure

## 0. 设计会话

| 步 | 状态 | 备注 |
|----|------|------|
| S1 范围 | human-ok | 五项行为 + S1–S7；第一项 ledger 遗留不修 |
| S2 候选 | human-ok | 见下方候选方案 |
| S3 契约 | human-ok | 无新对外业务 API；复用完成入口 |
| S4 风险 | human-ok | 历史 change 用 opt-in；夹具非弹窗 |
| S5 出口 | human-ok | VM/DoD + S1–S7 证据 |

## 候选方案与取舍

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 扩展 flow_gate + 共享引擎 | 接到真正完成入口 | 与现门禁同构 | 历史 change 需 opt-in | 高 | 采纳 | 门禁语义变更时重评 |
| B 新建第二任务/状态系统 | 隔离清晰 | 与台账双源冲突 | 低 | 否决：禁止第二状态源 | 规则层授权另建时 |
| C 仅新增手工命令 | 实现快 | 不算接到入口 | 中 | 否决：用户明确禁止 | 永不 |

## 质量属性 / QAS

| ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|----|------|------|------|------|---------------|
| QAS-1 诚实完成 | 缺一项证据仍宣称完成 | 入口拒绝全过 | overall≠pass 且 blocker 含缺项 | 闭包合取 | `python3 -m unittest tests.S1MissingEvidenceTests` |
| QAS-2 入口诚实 | 库测冒充 CLI | not_evaluated→补 CLI 后 pass | 状态跃迁可观察 | entry 错配规则 | `python3 scripts/acceptance_closure_accept.py`（S2） |
| QAS-3 最小返工 | 仅 C 缺 | 只开一张补验票 | open_count=1 且二次 created=[] | dispatch_gaps 幂等 | `python3 -m unittest tests.S5MinimalReworkTests` |

## Seam

本变更仅扩展既有完成入口语义；不引入新中间件、不改变部署拓扑。模块边界仍为工作流控制面脚本。

## W0 — Walking Skeleton

W0 N/A — 无新集成骨架需走通；可行性由 S1–S7 夹具与正式验收入口覆盖。理由：控制面脚本扩展，非新业务路径。

## 结构影响面

N/A：不触及目标业务仓公共接口。理由：变更面 = 编排与完成判定。

## 选型顺序

1. 约束：复用 VM/台账/完成入口，禁止第二状态源  
2. 本地：flow_gate / verify / 现有状态词  
3. 外查：未触发（未改变候选）  
4. 实验：S1–S7 夹具  

退出条件：S1–S7 退出 0 且 `verify.py acceptance-closure` PASS。

## 3′. 机制如何支撑（业务落地支撑）

| 业务结果 | 机制 | 证据 |
|----------|------|------|
| 缺证据不得全过 | 分母锁定 + overall 合取 | S1 |
| 入口/冲突/链路诚实 | entry / conflict_code / chain | S2–S4 |
| 只派缺项 | dispatch_gaps 幂等 + fingerprints | S5 |
| 原入口生效 | accept-coverage 强制；done opt-in | S7 |

构成深度见 `constituent-depth.md`（正交，不互替）。映射表权威落点 = `requirements-decomposition.md` §7。
