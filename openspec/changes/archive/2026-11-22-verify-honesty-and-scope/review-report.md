# Review Report: verify-honesty-and-scope

**Change**: `verify-honesty-and-scope`
**Fixed point**: worktree @ 环境戳 `9a1ff4726782`（无 git 仓库；对照台账戳 + 被审文件现态）
**审核范围**: `scripts/verify.py` · `openspec/config.yaml` G3 · `WORKFLOW.md` G3 相关行 · `docs/glossary.md` · `openspec/changes/verify-honesty-and-scope/**`
**结论**: `pass`
**返工模式**（`return` 时必填）：—（本轮非 return）
**attempt**: `2`（复审；前轮 attempt=1 为 `return-to-phase-3` / `微调回流`）
**被审产物集**: `scripts/verify.py` + `openspec/config.yaml`（G3）+ `WORKFLOW.md`（G3 被审产物集 / 命令表 all 行 / Phase 3 写入基准哈希条）+ `docs/glossary.md`（G3 核验绑定 / change 作用域隔离 / 双结论出口）+ change 内规约/契约/设计/证据/台账进度（只读）
**isolation**: `new-context`

> **硬隔离**：本轮独立 sub-agent（`engineering-code-reviewer`）、`isolation=new-context`；只读工具；未携带实现者中间推理。

## 复审对照（attempt 1 → 2）

| 意见 | 前轮级别 | Phase 3 表态 | 复审核验 | 状态 |
|------|----------|--------------|----------|------|
| **R1** | 🔴 阻塞 | `accept` | `_expand_landing_paths` 展开 `*`/`**`、只收 `isfile`；T05 落地为具体 `evidence/*.txt`；本 change `gate_files(G3)` 无非文件成员；`aggregate` = `784108108877`（与台账 G3 行一致）；**无 FileNotFoundError**；selftest「落地 glob 展开后 G3 哈希可算」绿 | **已关闭** |
| **R2** | 🟡 | `accept` | `spec_files` 经 `change_dirs(root)`，尊重 `--change` | **已关闭** |
| **S2** | 💭 | `accept` | config 尾注改为「无 paths：G4/G5/GA」；明示 G3 已声明 paths 可复算 | **已关闭** |
| **S3** | 💭 | `accept` | `evidence/unknown-change.txt` 现为 OpenSpec `fail`（`change-filter`）+ 业务 `pass`，与现码一致 | **已关闭** |

**编号意见表态完整性（复审核对）**：R1 / R2 / S2 / S3 均已在台账声明 `accept`（Phase 3 attempt=2）⇒ 无未表态意见。

## Standards

整体：回流修复点明确（落地 glob 展开 + 真实文件过滤；`spec_files` 接 filter；注释与证据刷新）。未见新的编码规范 / 12 种坏味道硬违规；selftest 含 glob 夹具，失败模式被钉死。

| # | 级别 | 发现 | 位置 | 建议 |
|---|------|------|------|------|
| — | — | 无新增 Standards 发现（前轮 S1≡R1 / S2 / S3 均已关闭） | — | — |

**硬违规**：无。

### 本轴未覆盖

- **正确性缺陷（功能语义是否「算对」的终裁）**：本流水线**无归属角色**（规约集已知空白）；本轴只标规范与坏味道，不裁定业务正确性。
- **安全漏洞（专项/渗透）**：不由本轴判定；架构级见 Architecture & Risk 轴；专项测试通道未在本流水线定义为角色，**不得**伪称已审。
- **性能退化**：不由本轴判定；证据通道 = **性能基准支援角色**（`testing-performance-benchmarker`，只出证据、不评判）。

## Spec

对照 `specs/verify-honesty/spec.md` R1–R7 / AC1–AC8 与契约 T01–T06、证据 selftest/all；复审聚焦前轮阻塞项 R1 与已接受建议项。

**已对齐（含回流后）**：

- R1/R7：三分计 + 双结论；SKIP 不计通过；有 FAIL ⇒ 非 0（unknown-change 证据已刷新）。
- R2：selftest rc=0；`all_check_names ≡ ALL_CHECKS`；含「落地 glob」夹具。
- R3：reports 缺质检 ⇒ FAIL 夹具在册。
- R4/R5：G3 成员 = paths∪展开落地、排 workpad；本 change 哈希可复算且与台账一致；进度无关 / 改 evidence 漂移夹具绿。
- R6：`change_dirs` 消费者 + **`spec_files` 已接 filter**（前轮 R2 已关）。
- Non-Goals：G4/G5 paths 未改；未新 gate-id。
- T06：未授权副本 ⇒ 死文档 / L-T06 — 符合降级，不挡 Spec pass。

| # | 级别 | 发现 | 规约依据 | 建议 |
|---|------|------|----------|------|
| — | — | 无新增 Spec 阻塞/建议项；**R1 已关闭** | R4 / R5 / AC4 / AC5 | — |

**编号意见（本轮无新增须表态项）**：前轮四条均已 `accept` 并核验关闭。

### 本轴未覆盖

- **正确性缺陷**：无归属角色（已知空白）；本轴只核对规约符合度 / 遗漏 / scope creep / 实现与规约矛盾，**不**充当独立正确性裁判。
- **安全漏洞**：规约符合度外的专项安全测试不由本轴判定；架构级见 Architecture & Risk。
- **性能退化**：不由本轴判定；通道 = **性能基准支援角色**（只出证据）。

## Architecture & Risk

> 本轴 **advisory**：不单独构成硬性违规；本轮 `pass` 由 Spec（R1 关闭）+ Standards 无硬违规驱动。

### Finding

| # | 类别 | 位置 | 发现 | 依据（ADR/design/QAS） | 建议 |
|---|------|------|------|------------------------|------|
| A1 | 失败模式 | `gate_files` / `_expand_landing_paths` | **已缓解**：落地 glob/非文件不再进入哈希成员；与 QAS-3「可复算绑定」对齐（复审实测） | design QAS-3 | 保持展开+isfile 纪律；勿回退为字面量 `**` 入成员 |
| A2 | 边界与耦合 | `spec_files` vs `change_dirs` | **已缓解**：delta walk 经 `change_dirs`；共享 `openspec/specs/` 仍全扫（有意） | design S-filter / R6 | 维持「共享全扫 / delta 过滤」边界注释 |
| A3 | 可运维性 | T06 / revision | 运行时副本未同步 ⇒ 死文档（L-T06 仍在） | design §6 / DoD 降级 | 归档登记遗留；用户授权后再同步 |
| A4 | 复杂度 | segment ∪ `ALL_CHECKS` | 差集仅 `change-filter` — 仍可接受 | R2 / R7 | 新增检查时同步两段 |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| ADR 一致性 | N/A | 本 change 未新开 ADR；无 ADR 冲突可核 |
| 数据所有权 | N/A | 无业务表/事件；状态权威仍在台账 |
| 安全（架构级） | N/A + 轻触 | 无鉴权/PII/密钥面；CLI 本地只读扫描 |
| 可运维性（发布/回滚） | N/A（业务） | 无业务部署；量具侧见 A3 |

### 隔离状态

- 独立 sub-agent：是（`isolation=new-context`）
- 只读工具：是（未改实现；仅写 `review-report.md` + 台账进度）
- 未隔离时不得宣称独立验证：不适用

### 本轴未覆盖

- **正确性缺陷**：无归属角色（已知空白）；本轴不做功能对错终裁。
- **安全漏洞**：本轴仅架构级检查，**不替代**安全专项测试/渗透测试；专项通道未定义为流水线角色，不得伪称已覆盖。
- **性能退化**：判定无归属；证据通道 = **性能基准支援角色**（只出证据、不评判）。更深结构债通道 = **架构体检**（独立流程）。

## Operations Readiness

N/A + 理由：本 change 为规则集 + 仓库内校验器硬化，无业务部署 / 数据迁移 / 对外契约发布。量具运维：T06 死文档仍登记；**G3 哈希现可复算**（前轮 Operations 阻塞前提已解除）。

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | N/A | 无业务发布面 |
| Rollback | N/A | 无业务发布面；规则/脚本可版本回退 |
| Observability | N/A | CLI 退出码 + 双结论 |
| Capacity | N/A | 无容量模型 |
| Failure modes | A1 已缓解；A3 仍在 | G3 可复算；副本不同步 |
| Runbook | N/A | 无业务 runbook |

## limitations

- 无 git 历史；diff 以工作区现态与 change 产物为准。
- `verify.py workpad` 现态对 **G0** 报复算不一致（台账 `9dd255c1825e` ≠ 复算 `a027e54640b3`）——属 **G0 上游 drift 信号**，不由本轮 Spec R1 范围裁定；供主 Agent reconcile，**不**据此改判本轮 G4 Spec 结论。
- `verify.py all` 仍可因 revision 副本落后 FAIL — 与 T06 advisory 死文档一致，不构成 Spec 阻塞。
- 未对全仓其它活动 change 做对抗性污染回归（除 selftest 隔离夹具）。

## 结论声明

**结论**：`pass`  
**返工模式**：—  
**阻塞项数**：`0`（前轮唯一阻塞 **R1 已关闭**）  
**verified（裁判判定，供主 Agent 写入台账）**：`true`

本结论只对上述覆盖范围成立；`pass` 不等于「代码没有问题」。本次因 Spec R1（G3 基准哈希不可复算）已在微调回流中修复并复算一致，故判 `pass`。
