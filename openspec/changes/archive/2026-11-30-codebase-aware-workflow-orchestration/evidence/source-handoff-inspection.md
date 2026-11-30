# 外部交接包核验（2026-11-30）

**文件**：`/Users/mjl/Downloads/zcode-openspec-cline-handoff.zip`
**SHA256**：`538c65aead4d97fddc28202a53254c385665194cdf18f1c08414eacc0641ddcc`
**大小**：29,871 bytes（解压后 63,671 bytes / 9 项）
**结论**：这是 **Cline Runtime 接入**交接包，**不是**缺失的《项目认知、CodeGraph 自动加载与代码复用优先》，其中 **没有 CB01–CB15**。

## 1. 包内清单

| 文件 | 内容 |
|---|---|
| README.md | 使用说明：开发会话 A + 独立验收会话 B；目标仓为 Gitee；不建议直接改 master |
| 01-architecture.md | 目标架构：Python 控制面 + Cline 执行面；DAG 三模式；上下文分层含 CodeGraph |
| 02-current-progress.md | 已完成切片与未完成项（真实 SDK/模型/独立验收均未完成） |
| 03-development-tasks.md | D01–D12 任务 DAG（复用既有入口，不重复建设） |
| 04-acceptance-criteria.md | A01–A12 冻结验收契约（五项闭环、正反样本、PASS/FAIL/NE） |
| 05-development-prompt.md | 开发会话指令 |
| 06-independent-review-prompt.md | 独立验收会话指令 |
| openspec-cline-integration.patch | 前次实验性增量补丁（**未应用**） |

## 2. 与本 change 的关系

- 它对应指令 §一 的“第 1 部分：此前冻结的工程交接契约及原始验收标准”。
- 其中与本次目标直接相关的条款：
  - **A05 上下文/CodeGraph**：真实查询、索引版本、按需加载、降级必须记录；反向样本含陈旧索引、越权读取、降级未记录。
  - **A03 六阶段控制器**：原 gate/verify、workpad 哈希复算、人工批准；反向样本含缺 G0/G2、伪造 verified、跳阶段、上游 drift。
  - **A07 恢复/幂等**、**A08 成本/模型**、**A09 审计/评审**、**A12 独立验收与发布**。
  - **D05** 明确要求“规则包、角色/技能、契约、CodeGraph 真实查询，缓存失效、上下文裁剪与敏感路径过滤”。
- 这些与 `evidence/capability-gap-matrix.md` 的 C2/C3/C12/C14/C17 一致，不构成新需求，属于补齐源材料。

## 3. 后续补齐

- 交接包本身**不含** CB 条款；CB01–CB15 与《项目认知、CodeGraph 自动加载与代码复用优先》全文
  已由用户另行提供并落盘：`evidence/source/codegraph-directive.md`（SHA256 fd670581…59cd）。
- 交接包、综合指令、CodeGraph 指令三者共同构成执行契约；CB 现状见 `evidence/cb-acceptance-map.md`。

## 4. 处置

- 已在 `proposal.md` 的源材料清单加入 `H01–H12`（对应 A01–A12）与 `D01–D12`，映射表逐条覆盖；
  `python3 scripts/verify.py --change codebase-aware-workflow-orchestration scope` 通过。
- patch **未应用**：仓库当前 HEAD 已包含更晚的 Cline runtime 提交，补丁需另行审计后再决定是否移植。
