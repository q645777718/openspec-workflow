# 需求拆解：tdd-readability-hardening

**需求源模式**: B（`prd-input.md` · 本会话）  
**知识库**: `AGENTS.md` · `WORKFLOW.md` Phase 3 · `.opencode/skills/tdd` · `codebase-design`  
**状态**: Phase 0 共同理解已确认（2026-11-17）；G0 pass

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 恢复 RGR | 规则层有意覆盖上游 `tdd`「Refactoring is not part of the loop」；每实现 slice 必做 Refactor | P0 |
| BP2 | Refactor 收口行 | 台账：每个 done 实现 ticket 须有 `refactor: done(<自述>) \| N/A(<理由>)`；禁止空 done | P0 |
| BP3 | G3 fatal 形状 | 缺合规 `refactor:` 行 ⇒ 不得过 G3；`verify.py` 新子命令 + 命令表 + Phase 3 检查项 | P0 |
| BP4 | companion skill | 新建本仓自建 `tdd-readability`：重申 RGR + 构造/Fixture 细则与正反例；**非** pinned | P0 |
| BP5 | Phase 3 必载 | 实现开场必读 companion；规程默认加载；preflight 查存在性 | P0 |
| BP6 | 构造/Fixture advisory | 软预算：构造参 ≥8、测试 arrange ≥3 个同域 `new` ⇒ 台账 advisory 记录；正反例在 companion | P1 |
| BP7 | 深模块挂钩 | companion / 规程显式链接 `codebase-design`（查阅，非新 session） | P1 |
| BP8 | 技能清单 | 技能数 32→33（+1 本仓自建）；AGENTS / skill-count / config 同步 | P0 |
| BP9 | 上游快照纪律 | **不改** `.opencode/skills/tdd/` 字节；差异登记在规则层 / UPSTREAM 允许差异 | P0 |

## 2. 跨能力业务交互

| ID | WHEN | THEN | 源能力 | 目标能力 | 失败策略 |
|----|------|------|--------|----------|----------|
| IX1 | 实现 ticket 标 done | 台账必须有合规 `refactor:` 行（自述或 N/A 理由） | TDD 实现 | G3 / workpad | fatal（形状） |
| IX2 | Agent 读到上游 `tdd` 的 no-refactor 句 | 以规则层 RGR 覆盖为准（显式点名冲突） | 上游 tdd 快照 | 规则层 opt-out | 覆盖；skills 基线仍绿 |
| IX3 | Phase 3 preflight / 实现开场 | `tdd-readability` 技能目录必须存在且被列入默认加载 | Phase 3 规程 | companion skill | preflight 拦截（存在性） |
| IX4 | 命中构造参 ≥8 或 arrange ≥3 `new` | 进度/Confusions **advisory** 记一条；**不**单凭此挡 G3 | 可读性纪律 | 台账 | advisory |
| IX5 | 跑 G3 / 闭环前机械核 | 必须可跑新 `verify.py` 子命令且接进命令表与 Phase 3 检查项 | 校验器 | 判据可达性 | 缺入口 = 实现未完成 |
| IX6 | 结构收口需要深模块词汇 | 查阅 `codebase-design`；不新开并行设计阶段 | companion | codebase-design | 查阅义务 |

- [ ] 无跨能力联动 —— **不适用**（上表已成文）

**需求对抗探针（至少一条）**：是否存在「`tdd` 与规则层对 Refactor 指令相反、却未显式覆盖」？→ 本 change 用 Q7=D 关闭。

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| 台账 `refactor:` 行 | 实现专家（FE/BE） | 主 Agent / G3 / verify | 形状权威在 workpad |
| `verify.py`〈新子命令〉 | 校验器 | Phase 3 检查项 / 命令表 | 名在 Phase 1 钉死 |
| `tdd-readability` SKILL | 本仓自建技能 | Phase 3 实现者 | 非 pinned 斜杠 |
| 规则层 RGR 覆盖声明 | AGENTS / WORKFLOW | 全体 Phase 3 Agent | 覆盖上游 no-refactor 句 |

## 4. 业务约束

- 规则变更类 change：DoD 须含运行时副本同步条（若用户授权）；未授权则 advisory 降级并登记死文档风险
- 串行 WIP=1、Maker≠Checker、G2 既有 fatal **不削弱**
- 机制术语（若新增「Refactor 收口行」等）写入 `docs/glossary.md`，不进 CONTEXT 冒充领域词时可两侧各留指针

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| Agent 仍服从上游 no-refactor 句 | 可读性无改善 | Q7=D 显式覆盖 + companion 重申 RGR |
| `refactor: done` 空话假完成 | fatal 形同虚设 | Q3=C 强制最短自述；N/A 须理由 |
| 软预算被当成 fatal | 门禁过严 / 风格审判 | Q2=D / Q9 明确构造侧 advisory |
| companion 无人打开 | 细则失效 | Q8=D 必读 + preflight 存在性 |
| 技能数口径漂移 | AGENTS 与 verify skill-count 不一致 | BP8 同步清单 |

## 6. Non-Goals（Q9=A 整包）

1. 不改上游 `.opencode/skills/tdd/` 任何字节  
2. 不把 `tdd-readability` 挂进 pinned 斜杠技能  
3. 不把「构造参数个数 / Builder 是否使用」做成 fatal  
4. 不回溯改造历史 change / 已归档实现代码  
5. 不新建独立流水线阶段；不削弱 Maker≠Checker / G2  
6. 不引入 DI 容器或强制某种语言的 DI 框架  

## 7. 业务落地映射

> 本 change 改的是**流水线自身**的 TDD 执行纪律（规则集 + 校验器 + 自建技能），不是目标业务产品功能；仍按「业务结果 ↔ 机制 ↔ 验收」成文。

| ID | 业务结果 | 方案机制 | VM/样本映射（Phase 1 钉 ID） |
|----|----------|----------|------------------------------|
| BL1 | Phase 3 每 slice 实际执行 Refactor（或合法 N/A） | 规则层 RGR 覆盖 + companion 重申 + 台账 `refactor:` 行 | G3 fatal 形状 / verify 子命令 |
| BL2 | 上游 no-refactor 与流水线指令不打架 | 显式覆盖声明 + UPSTREAM/差异登记；技能字节不变 | skills 基线仍 PASS |
| BL3 | 构造/测试夹具膨胀可被提示 | companion 正反例 + 软预算 advisory 记录 | advisory 台账行（非 G3） |
| BL4 | 判据可被发现并执行 | verify 子命令 + 命令表 + Phase 3 检查项 | 判据可达性双入口 |
| BL5 | 技能清单口径正确 | AGENTS 32→33 + skill-count / config | `verify.py skill-count` |

## 8. Phase 0 决策摘要

| ID | 结论 | 标注 |
|----|------|------|
| Q1 | 落点 = 规则层 + 自建 companion（不改上游 tdd 正文） | 用户明确选择 |
| Q2 | RGR = G3 fatal 形状；构造/Builder = advisory | 用户明确选择 |
| Q3 | `refactor:` 行 + 最短自述 / N/A 理由 | 用户明确选择 |
| Q4 | 新建 `tdd-readability`（含 RGR 重申）；非 pinned | 用户明确选择 |
| Q5 | 软预算 + 正反例 | 用户明确选择 |
| Q6 | 新 verify 子命令 + 双入口 | 用户明确选择 |
| Q7 | 规则层显式覆盖 no-refactor；skills 基线仍绿 | 用户明确选择 |
| Q8 | 实现必读 + 规程默认加载 + preflight 存在性 | 用户明确选择 |
| Q9 | Non-Goals 六条整包 | 用户明确选择 |
