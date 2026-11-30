# 专家级上下文继承、传递与隔离治理

本文件是 `expert-context-governance` change 的机制说明与五项闭环落点。
权威策略文件 = [`templates/context-governance.json`](../templates/context-governance.json)；
阶段读写清单 = [`templates/context-manifest.yaml`](../templates/context-manifest.yaml)（保留阶段权威，
末尾指向策略文件）；任务字段 = [`openspec/ext/task-graph.schema.json`](../openspec/ext/task-graph.schema.json)。

## 1. 审计：已有能力与缺口

| 已有 | 复用方式 | 缺口 |
|---|---|---|
| `templates/context-manifest.yaml` | 阶段 reads/forbidden/writes/budget 的权威清单 | 没有策略、权限、Session、溯源；未被 assembler 读取 |
| `wf/context.py` | 分层拼装（规则包/角色/任务/产物/CodeGraph）、敏感过滤、截断 | 无四策略、无完整性/污染/越权检测、无 provenance |
| `workflow_run.py` / `workpad` | Phase 3 真实门禁、候选、证据、checkpoint | 上下文来源未记录；同专家恢复未实现 |
| `task-graph` | 依赖、写集、状态机、handoff（artifact/open_items/blockers） | handoff 缺结构化 decisions/basis/constraints/acceptance/risks |
| Cline Runtime worker | 虚拟工具、无宿主文件/终端、usage/abort/snapshot/restore | 协议无 context/session 字段；未区分策略 |
| `rules_pack.py` | core/phase 规则包 | 语义禁读只做人审，无机器强制 |

## 2. 四种上下文继承策略

| 策略 | 用途 | 强制规则 |
|---|---|---|
| `ARTIFACT_ONLY` | 跨专家默认 | 只传结构化 handoff（artifacts/decisions/basis/constraints/deps/acceptance/risks）+ 任务契约 + 规则/角色；**禁止**会话消息、实现者笔记、评审草稿 |
| `SESSION_RESUME` | 同一 (task, owner) 重试/断点恢复 | 必须匹配 task_id、owner、task_version、input_hash、gate_hash；只携带**该专家该任务**的 session messages |
| `SELECTIVE_CONTEXT` | 调用方显式选择来源 | 只允许声明的来源；未声明/越权来源直接拒绝 |
| `FRESH_CONTEXT` | Phase 2/4、独立任务级评审 | **不继承** handoff/session/实现者中间推理/其他评审草稿；只给 specs/design/acceptance/diff/evidence 等评审输入 |

策略选择：任务可声明 `context_strategy`；否则按 phase/role 默认（Phase 2/4 与评审角色 → FRESH_CONTEXT，
其余 Phase 3 → ARTIFACT_ONLY）；同专家重试且有合法 session → SESSION_RESUME。

## 3. 跨专家交接契约（handoff.context）

```json
{
  "artifacts": [{"path": "design.md", "version": "rev:...", "sha256": "...", "summary": "..."}],
  "decisions": [{"id": "D1", "statement": "...", "basis": "...", "status": "accepted"}],
  "decision_basis": ["..."],
  "constraints": ["..."],
  "dependencies": ["T01"],
  "acceptance": ["..."],
  "risks": [{"id": "R1", "statement": "...", "mitigation": "..."}],
  "research": [{"topic": "...", "conclusion": "...", "source": "..."}]
}
```

完整性由 `wf/context_governance.validate_handoff` 强制：字段缺失、decisions/basis/constraints/acceptance
为空 ⇒ 拒绝派发；**不做静默截断**，决策与依据不得因 token 预算被丢弃（预算不足 ⇒ 拒绝）。
`graph.context_governance.enabled=true` 时，有依赖的任务必须提供完整 handoff。

## 4. 隔离不是提示词

| 层 | 强制点 |
|---|---|
| 控制器 | 来源白/黑名单（角色权限）、策略过滤、handoff 完整性、污染标记扫描、预算与 provenance |
| Worker | 只装载三个虚拟工具；`read_snapshot` 只读清单内路径；写路径必须在 `writePaths`；**未列清单的读是工具错误，穿越/越权写整单拒绝** |
| Session | 每 (task, owner) 一份 0600 记录；跨专家不传；恢复前校验身份/版本/输入哈希/门禁哈希；记录自哈希防篡改 |
| 评审 | FRESH_CONTEXT 在 assembler 层拒绝 session/handoff；worker 不接收 messages；不捕获评审 session |
| 污染 | 对**跨专家 handoff** 扫描 `[[IMPLEMENTER-PRIVATE]]` / `[[REVIEWER-DRAFT]]` / `[[SELF-ASSESSMENT]]` 等标记；specs/evidence 可合法引用标记作为测试数据；session 仅同专家私有，不跨专家 |

## 5. 溯源（provenance）

每个候选的 `context.provenance` 记录：策略、角色、阶段、来源列表（名称/哈希/字节/版本）、
artifact_versions、content_hashes、parent_task、child_task、session_id、token_estimate、
token_budget、checks（handoff_complete / contamination / permissions / required_preserved /
truncated / dropped）。Session 内容**不进入** candidate/evidence/审计日志，只存运行目录 `sessions/`。

## 6. 五项闭环

| 项 | 落点 |
|---|---|
| **产物** | `scripts/wf/context_governance.py`、`scripts/wf/session.py`、worker protocol/worker、task-graph schema、`templates/context-governance.json`、本文件、change `specs/` |
| **校验** | `python3 -m unittest tests.test_context_governance -v`（14）、`(cd runtime/cline && npm test)`（24）、`python3 scripts/context_governance_e2e.py --from-zcode deepseek`（真实多 Agent 正反向） |
| **门禁位置** | G2：specs/acceptance/equivalence/attack/design 的上下文契约；G3：单元/集成/npm 测试（真实 E2E 作为证据由独立验证复跑，G3 不执行真实模型）；G4：三轴评审确认无泄漏（仓库配置无 G4 机器路径 ⇒ 基线 NE，审查报告为准）；`workflow_run` 在派发前强制 handoff/权限/策略 |
| **双向样本** | 正向：D1/constraints/acceptance 跨专家到达 T02；同专家 SESSION_RESUME 恢复。反向：私有标记 `[[IMPLEMENTER-PRIVATE]]` 不出现在 T02/T03；FRESH 评审不含 D1/session；输入哈希错配 → 拒绝；越权来源 → 拒绝；污染标记 → 拒绝；handoff 缺 decisions → 拒绝 |
| **归属角色** | `engineering-software-architect` 定义 handoff/策略；`engineering-backend-architect`/`engineering-frontend-developer` 执行；`testing-integration` 负责 L2/L3 与真实多 Agent 测试；`engineering-code-reviewer`/`project-manager-senior` 以 FRESH_CONTEXT 评审；主 Agent 写台账与 provenance |

## 7. 运行

```bash
python3 -m unittest tests.test_context_governance -v
(cd runtime/cline && npm test)
python3 scripts/context_governance_e2e.py --from-zcode deepseek \
  --evidence-dir /abs/outside/context-e2e --json
```

真实 E2E 结果（本机）见 change 的 `evidence/context-e2e-summary.json`：四策略匹配、决策/约束/验收跨专家、
私有标记不泄漏、FRESH 评审隔离、SESSION_RESUME 恢复、错配拒绝且 worker 未被调用。

## 8. 已知边界

- Session 记录是**本机运行目录**的私有文件；跨机器/跨宿主恢复未实现。
- Token 估计按字符/字节近似，不是供应商精确 tokenizer；预算不足时拒绝而不是静默丢决策。
- 真实多 Agent E2E 的“独立评审”是模型角色隔离 + 控制器强制；**人类评审会话**仍属 A12/A03 范畴。
- `sandbox-exec` 在本机受联软 DLP 阻断；上下文治理不依赖 OS 沙箱，worker 仍建议 `--sandbox docker`。
