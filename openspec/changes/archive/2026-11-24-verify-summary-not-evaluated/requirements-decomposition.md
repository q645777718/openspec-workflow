# 需求拆解 · verify-summary-not-evaluated

**需求源模式**: B（用户修复指令 + 仓库现状）
**知识库索引**: `scripts/verify.py`（Report 汇总出口）+ `AGENTS.md` 门禁分级 + `WORKFLOW.md` 门禁质量 + `docs/glossary.md`

## 0. 需求条目

| REQ | 陈述 | 优先级 |
|-----|------|--------|
| REQ-TRI | 分组级三态：pass / fail / not_evaluated | P0 |
| REQ-NEV | 空组或全 SKIP ⇒ NOT EVALUATED，不得计入通过 | P0 |
| REQ-EXIT | 退出码 0/1/2；FAIL 优先于未评估 | P0 |
| REQ-JSON | JSON 含 overall 与 segments（状态 + 计数 + 检查清单） | P0 |
| REQ-SELF | 量具自证覆盖空组 / 全 SKIP / FAIL / 全空 / JSON 对齐 | P0 |
| REQ-DOC | 规则文档 / 执行文档 / 词汇表 / 引导文档同步 | P0 |
| REQ-COPY | 运行时副本同步且派生 revision 更新 | P0 |
| REQ-GUARD | per-check 判定、ADVISORY strict、命令表 42/42 不变（唯一例外：空闲态业务检查收敛为 SKIP） | P0 |

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 空闲仓库自检不再假绿 | 无活动 change 时业务段必须未评估 | P0 |
| BP2 | CI 能区分「通过」与「未评估」 | 退出码 2 是明确信号 | P0 |
| BP3 | 机器摘要可消费三态 | JSON segments 与文本同语义 | P0 |
| BP4 | 既有判定不被顺手改坏 | per-check 与命令表保持原样 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注（含 REQ ID） |
|----|---------------------|------------------|--------|----------|----------|--------------------------|
| — | — | — | — | — | — | 本 change 为校验器内部汇总语义，不涉跨能力业务事件 |

- [x] 无跨能力联动 —— 理由：本 change 只改校验器汇总出口，不产生跨能力业务事件或外部调用。

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| `Report._segment(names)` | 校验器 | `print_summary` / `json_payload` | 返回分组三态与计数 |
| `Report.exit_code()` | 校验器 | CLI / JSON 出口 | 0 / 1 / 2 |
| `all --json` | 校验器 | CI / 自动化 | 新增 overall 与 segments |

## 4. 业务约束

- 不得把 SKIP 计入 PASS。
- 不得引入 WARN 等第四种 per-check 状态。
- 不得新增 CLI 子命令。
- 不得以「默认放行开关」绕过三态。

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 既有 CI 把退出 0 当唯一绿灯 | 未评估态被忽略 | 文档明写 2 = 未放行；量具自证断言 |
| 为让干净态变 2 而改坏判定 | 既有门禁失真 | REQ-GUARD + 既有 selftest 全绿 |
| JSON 与文本分叉 | 自动化误判 | 同用 `exit_code()`；selftest 对齐 |
| 空闲态接线检查被收敛为 SKIP | 接线漂移要等活动 change 才暴露 | 已登记为已知风险，见 workpad |

## 6. Non-Goals（可选）

- 不改 CI 工作流文件（X9）。
- 不改 G0–G5 分级与 ADVISORY strict。
- 不新增子命令或 per-check 状态。

## 7. 业务落地映射（强制 · 与构成深度表正交）

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A
- **理由**：不适用（有可执行汇总行为）
- **触发条件**：不适用

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|------------|
| BL1 | 空组不再被读成业务通过 | `_segment` 在 0 个非 SKIP 时返回 `not_evaluated` | VS-R8-1 / T-NEV-01 |
| BL2 | CI 能区分未评估与失败 | `exit_code()`：FAIL 优先，其次未评估 | VS-R1-1 / T-EXIT-01 |
| BL3 | 机器摘要可消费三态 | `json_payload` 输出 overall 与 segments | VS-R8-1 / T-JSON-01 |
| BL4 | 既有门禁判定不被改坏 | per-check 分支与 ADVISORY strict 保持不变 | VS-R2-1 / T-GUARD-01 |

## 8. 必填澄清维度（Phase 0）

| 维度 | 结论 / 处置 | 证据落点 |
|------|-------------|----------|
| 业务解释歧义 | 已扫描 4 类，Q1–Q3 关闭 | clarify §2′/§2″ |
| 成功标准可否度量 | 退出码 0/1/2 + 文本标签 + JSON 字段 | clarify §0′ |
| 非目标是否明确 | CI 文件、G0–G5、子命令、WARN | 本文 §6 |

## 9. 类型驱动必答

| 维 | 答复 |
|----|------|
| 成功标准 | selftest 新增五类断言全绿；干净态 all 退出 2；活动态业务段 pass |
| 非目标 | CI 工作流 / G0–G5 分级 / 子命令 / WARN |
