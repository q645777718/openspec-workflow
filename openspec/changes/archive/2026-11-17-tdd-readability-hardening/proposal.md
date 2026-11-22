# Proposal: tdd-readability-hardening

## Why

Phase 3 使用上游 `tdd` 时，正文写明「Refactoring is not part of the loop」，把结构收口推迟到只审不修的 Phase 4。  
结果：Green 阶段的最短可过代码（冗长构造注入、测试里裸 `new`）缺少每 slice 收口，可读性持续恶化。

## What Changes

1. **规则层有意覆盖**：声明本流水线 Phase 3 **必须**走完整 Red→Green→**Refactor**；显式点名覆盖上游 no-refactor 句；**不改** `.opencode/skills/tdd/` 任何字节（`skills` 基线仍绿）。
2. **Refactor 收口行（G3 fatal 形状）**：每个标 done 的实现 ticket，台账须有 `refactor: done(<最短自述>)` 或 `N/A(<理由>)`；禁止空 `done`。
3. **机械核对**：新增 `verify.py` 子命令（名 Phase 1 钉死）+ 命令表 + Phase 3 检查项（判据可达性双入口）。
4. **本仓自建 companion** `tdd-readability`：重申 RGR + 构造/Fixture 软预算与正反例；挂钩 `codebase-design`；**非** pinned 斜杠。
5. **Phase 3 必载**：实现开场必读 companion；规程默认加载；preflight 查存在性。
6. **技能口径**：32→**33**（本仓自建 3→**4**）；`doc-config-governance` 与 AGENTS 清单同步。
7. **构造/Fixture**：≥8 构造参、arrange ≥3 同域 `new` → **advisory** 台账记录（不挡 G3）。

## Capabilities

| Capability | Change |
|------------|--------|
| `tdd-loop-readability`（新） | RGR 覆盖、收口行、companion、advisory 软预算、Phase 3 必载、verify 形状 |
| `doc-config-governance`（改） | 技能数 33 = 24 + 5 + 4；允许清单与权威口径句 |
| `criterion-reachability`（改） | 新子命令接入命令表 + Phase 3 检查项（双入口） |
| `gate-quality`（改） | G3 fatal 增列「Refactor 收口行形状」；构造侧保持 advisory |

## Out of Scope

见需求拆解 Non-Goals（Q9=A）：

- 不改上游 `tdd` 字节  
- 不 pinned `tdd-readability`  
- 构造/Builder 不做 fatal  
- 不回溯历史 change  
- 不新阶段；不削弱 Maker≠Checker / G2  
- 不强制 DI 框架 / 容器  

## Impact

| 区域 | 影响 |
|------|------|
| `AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md` | 规则层覆盖声明、Phase 3 规程、术语 |
| `.opencode/skills/tdd-readability/` | 新建 companion |
| `scripts/verify.py` + 命令表 + baselines | 新子命令；skill-count |
| `openspec/config.yaml` | gates / skills 计数若有字段 |
| 运行时副本 | 规则变更类 → DoD 同步条（授权后） |
| 目标业务仓代码 | **无直接改动**（仅约束之后的 Phase 3 行为） |

## Alternatives Considered

| 方案 | 结论 |
|------|------|
| A. 只改 `tdd/SKILL.md` 删 no-refactor | **否决**（违上游快照纪律） |
| B. 仅 advisory、无 G3 形状 | **否决**（根因无硬杠杆） |
| C. 规则层覆盖 + companion + verify（本提案） | **采纳**（Q1=D…Q9=A） |
| D. 新建 pinned 斜杠 | **否决**（安装面过大，Q9） |

## 需求对抗（摘要）

1. 不覆盖 no-refactor 只写 Builder？→ **否**（指令冲突，收益落空）  
2. 构造个数做 fatal？→ **否**（风格审判；Q2/Q9）  
3. 空 `refactor: done`？→ **非法**（须自述或 N/A 理由）  
4. 改上游 tdd 文件？→ **否**（Q7=D）  
5. companion 可选读？→ **否**（Q8=D 必读 + preflight）  
