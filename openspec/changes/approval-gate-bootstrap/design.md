# Design: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**范围权威**: `proposal.md` + Phase 0 对齐记录
**前置假设**: 宿主能提供进程/环境标记；非支持宿主按 fallback 处理

## 0′. 扫读摘要

| 字段 | 内容 |
|------|------|
| 架构一句话 | `/sdd` Step 0 → 宿主探测 → 写 approval-profile → 弹窗/回退确认 → 后续 gate 读取 profile |
| 关键 seam | 宿主探测 / 弹窗通道 / 身份验证 / 后续 gate |
| 难回退决策 | 首次启动新增人工确认步骤；默认身份 none，不追溯旧决定 |
| 人读 brief | `human-brief.md` |
| 构成深度 | 见 `constituent-depth.md` |
| 业务落地 | 本变更为工作流基础设施；主路径 N/A，理由见拆解文件 |

## 0. 设计会话

| 步 | 状态 | 说明 |
|----|------|------|
| S1 | human-ok | 用户确认首次启动自动探测 + 人工确认 |
| S2 | human-ok | 通道三态：host-popup / fallback / blocked |
| S3 | human-ok | 身份默认 none，强身份 opt-in |
| S4 | human-ok | 失败关闭与重放防护 |
| S5 | human-ok | 票序与验收样本已对齐 |

## 1. Architecture Overview

- 入口：`/sdd` 启动 Step 0。
- 核心：`bootstrap request` 探测宿主并写 PENDING profile；`bootstrap confirm` 记录人类确认与身份策略。
- 出口：`.flow/approval-profile.json`（READY/REJECTED/BLOCKED）供后续 gate 读取。
- 非目标：不在脚本内创建 UI；弹窗由 Agent 调用宿主工具完成。

## 2. 宿主与通道矩阵

| 宿主 | 识别 | 通道 | 首次启动行为 |
|------|------|------|--------------|
| ZCode | `ZCODE_*` / 父进程 | host-popup | Agent 弹窗确认通道 + reviewer，完成 smoke 后 READY |
| Cursor | `CURSOR_*` / 父进程 | fallback | 写 PENDING，展示 gate-request，CLI 确认后 READY |
| Claude Code | `CLAUDE*` / 父进程 | fallback | 同上 |
| Codex | `CODEX*` / 父进程 | fallback | 同上 |
| CI | `CI=true` | blocked | 写 BLOCKED，不继续 |
| 未知 | 无可靠标记 | fallback | 不声称弹窗 |

## 3. 状态与失败模式

- `PENDING`：request 已写，等待人类确认；不得派发阶段。
- `READY`：人类确认完成；后续 gate 可读取。
- `REJECTED`：人类拒绝审批通道；停止。
- `BLOCKED`：无人类通道/CI；停止。
- 失败：缺 reviewer、reviewer=runner、host-popup 未 smoke、identity 验证失败 → BLOCKED。

## 4. 身份策略

- 默认 `none`：`identity_verified=false`，只记录 reviewer 字符串。
- `hmac`：签名绑定 profile_sha256/gate/decision + nonce/过期；失败关闭。
- `command`/`oidc`/`github`：外部验证器，必须返回平台账号并绑定 profile hash。
- `--require-verified-identity`：未验证则拒绝 READY/final。

## 5. 后续 gate 复用

- gate 读取 approval-profile；缺 profile 或宿主变化 → 重新 bootstrap（`--force`）。
- profile 不是 workpad 状态源；决定仍写入 gate decisions ledger。

## 6. 机制如何支撑 / 业务落地支撑

- 本变更是工作流基础设施，没有业务结果落点；机制支撑为“首次启动即建立可核对的审批通道与身份策略”。
- 业务落地主路径 N/A 的理由与触发条件见 `requirements-decomposition.md`。

## 7. 候选方案与取舍

| 候选 | 方案 | 优点 | 缺点 | 可逆性 | 否决/改选触发 |
|---|---|---|---|---|---|
| A | 在 gate 脚本内探测宿主并写项目级 profile | 无额外服务；一次配置；可测试 | 宿主动态变化需重新 bootstrap | 高（删 profile 重来） | 宿主接口变化时 |
| B | 每项目手工维护配置文件 | 最可控 | 易忘、无法验证弹窗 | 高 | 有人工配置也能 READY 时 |

选择 A：把探测与失败关闭放在同一入口，避免“忘配置”。

## 8. 质量属性 / QAS

| QAS ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|---|---|---|---|---|---|
| QAS-1 | 首次 /sdd 启动 | 写 PENDING/READY/BLOCKED profile | 无 profile 时 gate 必须 BLOCKED，覆盖率 100% | bootstrap + gate 读取 | `python3 -m unittest tests.test_intent_gate` |
| QAS-2 | 伪造/重放身份 token | 拒绝 | 错签/过期/重放/换 out 目录均 BLOCKED | HMAC + nonce 台账 + profile hash | `python3 -m unittest tests.test_identity_verifier` |
| QAS-3 | 宿主不支持弹窗 | fallback，不声称弹窗 | profile.popup_verified=false | 宿主矩阵 | `python3 -m unittest tests.test_intent_gate` |

## 9. W0 走通骨架

- **N/A + 理由**：本变更为本地脚本/规则接线，无跨进程或新基础设施运行时；端到端由
  “bootstrap → profile → gate 读取” 测试覆盖（AS-BOOT-1/AS-REUSE-1）。
