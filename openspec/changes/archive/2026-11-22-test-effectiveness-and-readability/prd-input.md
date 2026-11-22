# PRD 输入（需求源模式 B：本轮会话归档）

## 来源

- 用户任务：openspec-workflow 规则集上串行落地 **三 change 计划**（WIP=1）；A/B 已归档；本文件锚定 **Change C = `test-effectiveness-and-readability`**。
- 用户指令：`进入change c`（2026-11-22）。
- 约束（沿用 A/B 定稿）：仅 Python 标准库；新语义门禁先 advisory（`ADVISORY_CHECKS` / `--strict`）；运行时副本未授权不改。

## 三 change 计划（Focus = Change C）

| 代号 | Change 名 | 本轮关系 |
|------|-----------|----------|
| A | `intent-adaptive-intake` | 已归档 |
| B | `architecture-fitness-gates` | 已归档（含 attempt=2 拒假证据） |
| **C** | `test-effectiveness-and-readability` | **本次交付** |

## Change C 定稿意图（来自三 change brief）

1. **测试有效性证据（test-evidence）**  
   覆盖矩阵不再只证明「声明覆盖」，而要证明测试真的执行过。  
   产物：扩展 `templates/test-strategy.md` §5（覆盖率阈值 / 变异 / 属性测试 / CI / flaky）；新增 `templates/evidence/test-results.md`（汇总 + 明细测试 ID↔结果）；`coverage-matrix` 纪律：passing 行须能追到 test-results 的测试 ID。  
   **合并标准**：`verify.py test-evidence` 可核对命令/时间/结果；passing 无匹配 ID、G3 下 P0 仍 planned、gap 无 owner+处置 → 默认 ADVISORY，`--strict` 升 FAIL。

2. **代码质量度量（quality-metrics）**  
   可读性由项目声明的 lint/复杂度/重复率/公共 API 文档/依赖安全命令提供证据，**不绑定语言**。  
   产物：`templates/evidence/quality-metrics.md`；`templates/review-report.md` 增加「代码质量度量」节。  
   **合并标准**：`verify.py quality-metrics` 固定行齐全；每行命令+阈值+结果或 `N/A: 理由`；默认 advisory，`--strict` 升 FAIL。

3. **接线与自证**  
   强化 `check_coverage`（禁占位证据）；强化 `check_refactor_log`（收口自述须含度量/理由，空泛 → ADVISORY）；命令表 / AGENTS advisory / config G3·G4 / ALL_CHECKS / BUSINESS_SEGMENT / selftest 正负样本。

## 非目标（整包摘要）

- 不把 test-evidence / quality-metrics 默认升为独立 fatal gate-id。
- 不硬编码 Java 或具体语言栈命令（项目自提供命令；`standards/java.md` 仅示例）。
- 不引入第三方依赖；不 vendor 新引擎。
- 未获用户授权时不同步运行时副本（降级 advisory + 死文档风险登记）。
- 不重开 A/B 能力范围（intake/trace/architecture-fitness 已交付）。
