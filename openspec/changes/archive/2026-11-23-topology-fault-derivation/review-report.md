# Review Report: topology-fault-derivation

**Change**: `topology-fault-derivation`
**Fixed point**: `master` 工作区 @ 规则集 revision `e5bb02328ae8`（G3 attempt 2 基准 = `94c14204d300`；证据 `evidence/verify-all.txt`）
**审核范围**: 本 change 段（`scripts/verify.py` 的 `check_fault_derivation` / `_md_data_rows` / `_MD_*` 常量 / selftest fault 样本 / `commands` 接入；`templates/**` 指针；`AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md` / `scripts/invariants.json` / 两份运行时副本）+ 首轮两处阻断的回归面；**不**含工作区中前序 change 的未提交改动
**结论**: `pass`
**返工模式**: `—`
**attempt**: 2
**审查者角色**: `engineering-code-reviewer`（只审不修）
**isolation**: `new-context`（独立 subagent context；未读取实现者中间推理，本轮全部结论由实跑重建）
**被审产物集**: 实现（`scripts/verify.py` 的 `check_fault_derivation` / `_md_data_rows` / `_FAULT_*`、`_MD_HEADER_HINTS`、`_MD_DATA_SKIP` / selftest 四条 fault 负样本 + 非 strict 样本 / `commands` 接入；`templates/test-strategy.md` §4′/§4″；`templates/acceptance-samples.md`、`templates/execution-contract.md` 指针；`AGENTS.md` advisory 清单与 Phase 3 形状；`WORKFLOW.md` 命令表、Phase 2 新增检查项与 Phase 3 检查项；`docs/glossary.md` 术语；`scripts/invariants.json`；`runtime-skills/sdd/SKILL.md`、`runtime-skills/workflow-conductor/SKILL.md`）+ 规约（`specs/fault-derivation/spec.md`）+ 证据（`evidence/**`）
**独立验证判定（裁判）**: `verified: true`（本裁判判定；由主 Agent 写入台账，裁判不写台账）

## 结论

本结论**只对该覆盖范围成立**；`pass` **不等于**「代码没有问题」，也**不等于**「其余未审维度已覆盖」。

**结论**：`pass`（Standards / Spec / Architecture & Risk 三轴；isolation=new-context；attempt 2）。**返工模式**：`—`。

**首轮两处阻断均已关闭（实证见下）**：

1. **P1（§4′ N/A 短路）→ 关闭**。`check_fault_derivation` 改为**先解析 S1–S7 数据行**，`> N/A:` 仅在「无数据行」时生效；N/A 与数据行并存记 FAIL。首轮探针（合法表 + `> N/A:` + flaky 断言 + 结论「未抓住」）本轮 `--strict` = **FAIL**，一次报出三条问题（N/A 并存 / flaky 禁语 / 结论未抓住）；同一文件去掉 N/A 行仍是 FAIL，合法性对照（仅 N/A + 理由、无表）为 PASS，空理由 N/A 为 FAIL。新增常驻负样本「§4′ N/A 与数据行并存 → fault-derivation FAIL」在 `selftest` 中真实执行并抓住。
2. **P2（Phase 2 缺接线）→ 关闭**。`WORKFLOW.md` Phase 2 检查项新增「拓扑故障推导对齐」（第 556–558 行，位于 Phase 2 代码围栏内），含命令、证据要求、「N/A 不得与数据行并存」与「缺表 / 触发无反向 / 结论未抓住 ⇒ 退回 Phase 1」路由；该分级的 `fatal（形状）` 与规约 VM 的 FD-R1-1 / FD-R4-1 `fatal` 一致（子命令默认仍 advisory，与 AGENTS 对 G3 的既有拆分同构）。

**同时关闭/确认的两项**：S2（`_md_data_rows` 过滤面）已恢复旧集合 `_MD_DATA_SKIP`（`项`/`字段` 仅用于无分隔行的表头识别），本轮探针确认 `| 项 | … |` / `| 字段 | … |` 数据行不再被丢弃；规则集 revision 升为 `e5bb02328ae8`，两份运行时副本派生标记同值、`copies` sha256 一致；G3 以「先证据后冻哈希」重过（attempt 2 = `94c14204d300`），`workpad` 复算最新行通过。

**剩余非阻断项**（详见各轴，均不改变 `pass`）：S3（死代码）、A2（`high_risk` 正则过宽）、A3（ADR 一致性证据口径）、P3（T04 的共享规约同步 checkbox 仍为 `[x]` 而实际未同步，Phase 5 收口）、N1（`evidence/test-results.md` 未随本轮新增第 4 条变异刷新）、N2（「拓扑故障推导」未入词汇表，GC advisory）。

## 复跑证据（本轮实际执行）

```
$ python3 scripts/verify.py fault-derivation --change topology-fault-derivation --strict
  ✅ fault-derivation: PASS
       topology-fault-derivation/test-strategy.md: fault-derivation checked（触发 2/7）
PASS=1 FAIL=0 SKIP=0
「OpenSpec 产物齐全」: pass
「业务门禁通过」: pass

$ python3 scripts/verify.py selftest        # 97 行输出，grep -c '❌' = 0，退出码 0
✅ selftest 能力补全正样本：clarify/…/selection-order/fault-derivation 全 PASS
✅ selftest 抓住：删已触发 S1 → fault-derivation FAIL
✅ selftest 抓住：断言写线程刚好醒来 → fault-derivation FAIL
✅ selftest 抓住：§4″ 结论未抓住 → fault-derivation FAIL
✅ selftest 抓住：§4′ N/A 与数据行并存 → fault-derivation FAIL     ← 本轮新增
✅ selftest fault-derivation 非 strict：PASS + ADVISORY 行

$ python3 scripts/verify.py commands --change topology-fault-derivation
  ✅ commands: PASS
       子命令 42 个 / 命令表列出 42 行

$ python3 scripts/verify.py revision
  ✅ revision: PASS
       关键文档集 = AGENTS.md + WORKFLOW.md + docs/glossary.md
       复算 revision = e5bb02328ae8
       /Users/amireux/.zcode/skills/sdd/SKILL.md → e5bb02328ae8
       /Users/amireux/.cursor/skills/sdd/SKILL.md → e5bb02328ae8

$ python3 scripts/verify.py copies
  ✅ copies: PASS
       /Users/amireux/.zcode/skills/sdd/SKILL.md: sha256 d7c4340abd37a382…
       /Users/amireux/.cursor/skills/sdd/SKILL.md: sha256 d7c4340abd37a382…

$ python3 scripts/verify.py all --change topology-fault-derivation
PASS=39 FAIL=0 SKIP=0
「OpenSpec 产物齐全」: pass
「业务门禁通过」: pass

$ python3 scripts/verify.py workpad --change topology-fault-derivation
  ✅ workpad: PASS
       核对 5 行门禁记录（1 份台账）
       G2（…/workpad.md）：历史行（已被同门禁的后续行取代）⇒ 不复算哈希
       G3（…/workpad.md）：历史行（已被同门禁的后续行取代）⇒ 不复算哈希

$ python3 scripts/verify.py reports --change topology-fault-derivation
  ✅ reports: PASS
       核对 2 份报告（2 份命中）
```

**首轮 P1 探针复跑（只读；`/tmp` 临时夹具，未修改仓库）**：

```
[good table]                              strict=True -> PASS  （触发 1/7）
[first-round probe: 合法表 + > N/A + flaky + 未抓住]
                                          strict=True -> FAIL
    ADVISORY: ERROR: … §4′ N/A 不得与七信号数据行并存 | WHY: … | FIX: 删除 > N/A 行，或删除七信号表只留 N/A
    ADVISORY: ERROR: … §4′ S1 断言含反 flaky 禁语 | FIX: 改为可观察最终状态/计数/时延
    ADVISORY: ERROR: … §4″ 结论须为「抓住」（当前 '未抓住'） | FIX: 改结论为 抓住 或修测试
[同一文件去掉 > N/A 行]                    strict=True -> FAIL（flaky + 未抓住）
[合法整节 N/A（无表、含理由）]              strict=True -> PASS（§4′ N/A ok）
[N/A 理由为空]                             strict=True -> FAIL（§4′ N/A 无理由）
[高风险且无 §4′ 节]                        strict=True -> FAIL（高风险缺 §4′）
```

**S2 回归探针**：

```
_md_data_rows("| 项 | b |\n|---|---|\n| 项 | x |\n| 字段 | y |") -> [['项','x'], ['字段','y']]   # 数据行保留
_md_data_rows("| 项 | b |\n| x | y |")                        -> [['x','y']]                     # 无分隔行时识别表头
_MD_DATA_SKIP = {#, ID, 标准, 候选, 需求 ID, 检查项}  _MD_HEADER_HINTS = 前者 + {项, 字段}
```

## Standards 轴

| ID | 发现 | 类型 | 处置 |
|----|------|------|------|
| S1 | 未改 `.opencode/skills/**`；`skills` 基线 80/80、`experts` 17/17 全绿 ⇒ 上游技能字节未被触碰 | 合格 | accept |
| **S2** | **已修复**：`_md_data_rows` 的数据行过滤恢复为旧集合 `_MD_DATA_SKIP`（`项`/`字段` 从后置过滤移除，只保留在无分隔行的表头识别 `_MD_HEADER_HINTS` 中）。回归探针确认数据行不再被误丢，旧表头识别能力保留 | 合格（回归关闭） | accept |
| S3 | `check_fault_derivation` 仍有死代码：① 第 4012 行 `na_hit, na_reason = _cc_na_marker(...)` 的结果随后被覆盖、从未使用；② 第 4087–4090 行 `if high_risk and not triggered and not any(…): pass` 为空操作（注释自认「already covered by per-row」）。不影响判定，属可读性债 | 判断项（坏味道） | accept（建议后续 change 顺手删除；非阻断） |
| S4 | 失败信息前瞻达标：问题统一走 `_ew(msg, why, fix)`，本轮新增的 N/A 并存错误带完整 `ERROR` / `WHY` / `FIX` 三要素 | 合格 | accept |
| S5 | 仅标准库；未新增第三方依赖（architecture-fitness AC1） | 合格 | accept |
| S6 | 新逻辑仍沿用既有 advisory 检查结构（`change_dirs` → problems/notes → `_advisory_status` + `_advisory_prefix`），命名与相邻检查一致 | 合格 | accept |
| S7 | Phase 2 新增项以**非 strict** 调用 `fault-derivation`，同时把它判为 `fatal（形状）`；机判此时为 `PASS + ADVISORY`，须由 QC 读 ADVISORY 行后按 fatal 处置（条目已写明「不得只记 advisory 放行」，不构成缺陷） | 判断项（可读性） | accept（可选改进：该条目写 `--strict` 使机判与 fatal 分级一致，减少人工判读） |

### 本轴未覆盖

- **正确性缺陷**（断言是否真能抓住目标缺陷）→ **已知空白**：本流水线无归属角色（规约集登记的已知空白；触发条件 = 为其设立角色的 change 被提出时）。
- **安全漏洞** → 架构级检查归 Architecture & Risk 轴；**安全专项测试 / 渗透测试**无归属角色，不由本轴替代。
- **性能退化判定** → 性能基准支援角色（`testing-performance-benchmarker`）只出证据、不评判 ⇒ 判定无归属角色。
- **架构债热点扫描** → 架构体检（独立流程 `improve-codebase-architecture`）。

## Spec 轴

| ID | 发现 | 引用 | 级别 | 处置 |
|----|------|------|------|------|
| **P1** | **已关闭**：§4′ 先解析 S1–S7 数据行，`> N/A:` 只在无数据行时作为整节 N/A；N/A 与数据行并存 ⇒ FAIL。首轮探针在本轮 `--strict` 下 FAIL（三条问题齐报），合法 N/A（无表 + 理由）PASS、空理由 FAIL、高风险缺节 FAIL | R1 Scenario「缺表」、R2「flaky」、R3「未抓住」；AC2 | 阻断（已修） | **closed** |
| **P2** | **已关闭**：`WORKFLOW.md` Phase 2 检查项段（代码围栏内）新增「拓扑故障推导对齐」，含命令 + 证据 + N/A 并存禁令 + 退回 Phase 1 路由；`AGENTS.md`「判据可达性」义务 ② 的两个入口（命令表 + 所指阶段检查项）自此齐备。分级 `fatal（形状）` 与 VM 的 FD-R1-1 / FD-R4-1 `fatal` 一致；AGENTS 的 advisory 12 类指子命令默认值，与本项不冲突（该拆分在 AGENTS 对 G3 的表述中已先例化） | `AGENTS.md` 判据可达性义务 ②；spec 第 82、85 行 | 阻断（已修） | **closed** |
| P3 | T04 的 `[x] 共享规约与索引已同步` 仍与事实不符：`openspec/specs/fault-derivation/` 不存在、`openspec/specs/INDEX.md` 无该 capability 行 | T04 Acceptance criteria；Phase 5 归档 & 同步 | 判断项（自述可核对性） | accept-with-followup：Phase 5 同步后复算 sha256 并回填 INDEX；本轮**不**作为阻断（与首轮同一判定） |
| P4 | 无 scope creep：Temporal / 默认升 FAIL / 改上游技能 / Change E dogfood 均在 Out of Scope，检索无实现痕迹 | proposal Out of Scope；AC1–AC4 | 合格 | accept |
| P5 | `design/` 五文件为显式指针（唯一权威 = change 根同名文件，不复制表体），非第二真相 | QC advisory #2；AC2 | 合格 | accept |
| P6 | 规约形状未变且合格：VM 8 行 × 6 列；R↔V 闭合；DoD 全 `[x]` 且含副本同步条；正文无带扩展名路径、无代码块 | 规约集 fatal ②③④；防再漂移条 | 合格 | accept |
| P7 | R1–R4 映射在 P1 修好后**完全成立**（七行/断言/反向/接线 + 副本），并由本轮六条控制探针覆盖正反两向 | 规约 R1–R4 | 合格 | accept |
| N1 | `evidence/test-results.md` 未随本轮刷新：仍为「通过 4」/ T-FD-1…T-FD-4 / 时间戳 23:17；第 4 条变异只出现在 `evidence/fault/selftest-catch.txt`。不矛盾（4 个声明测试仍全 pass），但证据集对新增样本的可追溯性不完整 | `test-evidence` 判据；证据形态纪律 | 判断项 | accept-with-followup：补 `T-FD-5` 行或注明第 4 条变异归属 FD-R1-1；非阻断 |
| N2 | 「拓扑故障推导」未进 `docs/glossary.md`（现有词条为「故障推导表」「反向验证（测试）」「识别信号」）。属新门禁条目名而非机制新术语，GC 为 advisory | AGENTS `GC`；词汇表单一权威 | 判断项 | accept（advisory；若后续作为正式术语使用再入表） |

### 测试质量维度处置

- **本次新增/修改验证项的可证伪性**：`FD-R1-1` `FD-R2-1` `FD-R3-1` 的必失败侧由 `selftest` **四条**真实变异执行（删已触发 S1 / flaky 断言 / 未抓住 / **N/A 与数据行并存**），本轮实跑退出码 0、`❌` 计数 0，命令与输出来自 `verify.py selftest` 本体 —— **通过**。
- **首轮指出的用例设计缺口已闭合**：P1 的等价类「§4′ 表存在 + `> N/A:` 行」现由新增负样本常驻覆盖，且不再依赖评审时 `/tmp` 探针 —— **通过（该证据现在仓库内可复跑）**。
- **不由本轴判定**：目标项目的测试有效性（flaky 率、覆盖率门槛、变异得分）→ 由 Phase 2 质检（`project-manager-senior`）按 `test-quality` R1/R2/R3 核对；本轴只核对本 change 自测证据是否真实执行。

### 本轴未覆盖

- **正确性缺陷** → 已知空白（无归属角色；触发条件 = 为其设立角色的 change 被提出时）。
- **性能退化判定** → 性能基准支援角色只出证据、不评判 ⇒ 判定无归属角色。
- **安全专项测试 / 渗透测试** → Architecture & Risk 轴只做架构级检查，不替代；该类无归属角色。
- **目标项目 dogfood（Change E）** → 独立后续流程。

## Architecture & Risk 轴

> 首轮 advisory 口径：先给结论与证据，不把判断写成硬性违规。引用同 change 的 `architecture-fitness.md`。

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | 存在 | `openspec/changes/topology-fault-derivation/architecture-fitness.md` §1–§4 |
| 高优 QAS fitness | 通过 | §2：QAS-FD-1 = `fault-derivation --strict`（本轮 PASS，触发 2/7）；QAS-FD-2 = `selftest`（本轮 exit=0，四条 fault 负样本均抓住） |
| Seam 影响面 | N/A（有理由） | §3 S-1：无 seam / 公共 API / 跨进程变更；本轮抽查无新增 import、无对外接口变化，与声明一致 |
| ADR 一致性 | 形式 N/A，实质有可改进处 | §4 整格 N/A（「ADR-0001 位于 change 目录」）。ADR-0001 的 Constraints / Consequences / Revisit Triggers 与实现一致，但把「ADR 存在」写成 N/A 的理由偏弱（见 A3，非阻断） |

### Finding

| # | 类别 | 位置 | 发现 | 依据 | 建议 |
|---|------|------|------|------|------|
| **A1** | 失败模式（判据可被短路） | `check_fault_derivation` | **实质已关闭**：代码层新增「N/A 与数据行并存 ⇒ FAIL」守卫，并有常驻负样本；首轮指出的「文档约定可关闭判据」不再成立。**文档化未做**：`design.md` / `architecture-fitness.md` 仍未把该失败模式列为一行 | 首轮 A1；本轮代码 4032–4043、selftest 第 70 行 | 守卫已足够支撑 `pass`；建议后续把该失败模式补进 design 或 §3（非阻断） |
| A2 | 误报面（过严） | `high_risk = re.search(r"\|[^|\n]*高[^|\n]*\|", sec1)` | 正则在任一单元格匹配「高」，会命中「提高 / 最高 / 高可用」，把低风险策略误判为高风险。方向为过严（不放行坏件），仅造成无谓返工 | template §4′「高风险或任一信号触发时本表必需」 | advisory：收紧到层级列的精确值（`高`/`high`） |
| A3 | ADR 一致性（证据口径） | `architecture-fitness.md` §4 | ADR-0001 存在且 Accepted，却整格 N/A；其 Consequences（须记录 advisory 结论）与 Revisit Triggers 实际可核对，且本 change 已履约 | ADR-0001；QC advisory #6 | advisory：填 ADR-0001 的 Consequences / Revisit Triggers，N/A 理由收敛为「无跨 change 难回退决策」 |
| A4 | 单一权威 / 数据所有权 | glossary / template §4′ / spec R1 | 七信号三处逐字一致、无冲突；表体只在测试策略模板，样本与契约只放指针（AC2 达成），不构成第二定义点 | AC2；同事实唯一权威落点 | accept |
| A5 | 派生副本一致性 | `invariants.json`、两份运行时副本 | 复算 revision = `e5bb02328ae8`，两份副本标记同值；`copies` sha256 相同（`d7c4340abd37a382…`）。「先冻结规则集、后同步副本」由「复算值 = 标记值」间接证明 | 防再漂移三纪律 | accept |
| A6 | 证据所有权 / 可复算 | workpad G3 attempt 2 = `94c14204d300`；`evidence/verify-all.txt` | `workpad` 复算**每个门禁最新行**并 PASS ⇒ 证据在代码改动后重新冻结，未出现「先冻哈希后改实现」；`test-results` / `coverage-matrix` / `requirement-trace` 互相一致（见 N1 的时效性小缺口） | 基准哈希链；先证据后冻哈希 | accept |
| A7 | 规则层分级单一权威 | `WORKFLOW.md` 第 556 行 `fatal（形状）`；`AGENTS.md` 第 111 / 115 行 | 新增 Phase 2 fatal 项未写进 AGENTS 的 Phase 2 ①–⑱ 枚举。核查既有先例：Phase 2 的「范围闭包」「能力补全 · selection」「完成判定五门合取」同样只在 `WORKFLOW` 清单中判 fatal、不在 AGENTS 枚举内 ⇒ **本项与既有实践一致，不构成新的第二定义点**；且分级值与 spec VM 的 `fatal` 相符 | `AGENTS.md` 门禁分级；既有 Phase 2 清单 | accept（可选：AGENTS Phase 2 段补一句「其余 fatal 项见执行文档清单」，消除枚举被误读为闭集的风险） |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| 回滚 / Rollback | N/A | 规则集文本 + 本地校验器；回滚 = `git revert`，无部署与数据迁移 |
| 数据所有权 / 迁移 | N/A | 无持久化状态、无 DB/DDL/迁移（各票「改状态」为 N/A 或仅文档） |
| 容量 / Observability | N/A | 离线一次性执行，无服务容量与运行时遥测面 |
| 安全（鉴权 / 密钥） | N/A | 无鉴权面、无密钥读写；selftest 夹具在临时目录种子并丢弃 |

### 隔离状态

- 独立 sub-agent：**是**（`isolation: new-context`；本轮在独立 context 中由实跑重建全部结论）
- 只读工具：**是**（仅执行只读检查与 `/tmp` 临时夹具；仓库内唯一写入 = 本报告）
- 未隔离时不得宣称独立验证：本轮已隔离，独立验证判定有效 → `verified: true`
- **未**读取实现者中间推理，**未**以首轮结论替代本轮实跑

### 本轴未覆盖

- **正确性缺陷** → 已知空白（无归属角色）
- **安全漏洞专项测试 / 渗透测试** → 本轴只做架构级检查，不替代；该类判定无归属角色
- **性能退化判定** → 性能基准支援角色只出证据、不评判 ⇒ 判定无归属角色
- **生产可运维性实测** → Change E dogfood，独立后续 change

## 代码质量度量

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A | `evidence/quality-metrics.md` 整表 N/A：本 change 不交付目标应用业务代码 |
| 复杂度 | N/A | 同上；`check_fault_derivation` 单函数内聚，新增逻辑为「先取行、后判 N/A」的线性分支，未加深嵌套 |
| 重复率 | N/A | 同上；与既有 advisory 检查同构属有意的模式复用 |
| 公共 API 文档 | N/A | 无对外 API；函数 docstring 存在 |
| 依赖 / 安全 | 合格 | 仅标准库；`skills` 80/80 基线未动 |

## Operations Readiness

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | N/A | 规则集 + 校验器，无部署单元 |
| Rollback | N/A | `git revert`；无状态迁移 |
| Observability | N/A | 离线一次性执行 |
| Capacity | N/A | 无服务容量面 |
| Failure modes | 已缓解 | 首轮唯一实质失败模式（N/A 短路）已加守卫 + 常驻负样本；A2 的过严误报仍在（advisory） |
| Runbook | N/A | 无运维操作 |

## limitations

- **本结论覆盖不到**：产品语义正确性（断言能否真抓住目标缺陷）、安全专项/渗透测试、性能退化判定、目标项目 dogfood —— 按各轴「本轴未覆盖」的通道处置；`pass` **不等于**「全部实现都没问题」。
- **未覆盖的改动面**：工作区中前序 change（ambiguity-scan / implement-trace / selection-order 及其模板、`docs/examples/**`、`openspec/specs/INDEX.md`）的未提交改动未纳入本次判定。
- **未解决的未知**：① P3 的共享规约同步由 Phase 5 完成，届时 INDEX sha256 须按落盘内容复算；② `evidence/test-results.md` 未刷新（N1），若后续把第 4 条变异提升为独立 VM/测试 ID，须同步 `coverage-matrix` / `requirement-trace`；③ AGENTS 的 Phase 2 枚举是否应显式声明「非闭集」（A7 的可选改进）。
- **证据形态**：本轮 P1 关闭的决定性证据已进入仓库（`selftest` 第 70 行 + `evidence/fault/selftest-catch.txt`），不再依赖 `/tmp` 探针；探针仅作为交叉验证保留在报告中。

## 结论声明

本结论只对上述覆盖范围成立；`pass` **不等于**「代码没有问题」。首轮两处阻断项经本轮实跑确认关闭，剩余项均为非阻断的判断项或 Phase 5 收口义务。

## 意见表态汇总

- **上轮（G4 attempt 1）意见表态**：P1 = return（已修，**closed**）；P2 = return（已修，**closed**）；A1 = 随 P1 返工（**实质 closed**，文档化未做）；S2 = accept-with-followup（**已修**）；P3 / A2 / A3 = accept-with-followup（**仍未做，继续挂账**）；S3 = accept（**仍在**）；S1 / S4 / S5 / S6 / P4 / P5 / P6 / P7 / A4 / A5 / A6 = accept。
- **本轮新意见**：S7（非 strict 调用 vs fatal 分级，accept-可选改进）、N1（test-results 未刷新，accept-with-followup）、N2（术语未入表，advisory）、A7（Phase 2 分级枚举，accept + 可选改进）。
- 无「未表态」项；无 `blocked` 项。

## 复核记录（上轮 → 本轮）

| 上轮项 | 本轮证据（实跑） | 判定 |
|--------|------------------|------|
| **P1** §4′ N/A 短路 | 代码：先解析 S1–S7 数据行，`if not rows` 才认 N/A；数据行 + N/A ⇒ `ERROR: §4′ N/A 不得与七信号数据行并存`。探针：首轮组合 `--strict` = FAIL（三条问题）；合法 N/A（无表+理由）PASS；空理由 FAIL；高风险缺节 FAIL。selftest 第 70 行新增负样本抓住 | **closed** |
| **P2** Phase 2 缺接线 | `WORKFLOW.md:556–558` 新增「拓扑故障推导对齐」（命令 + 证据 + N/A 并存禁令 + 退回 Phase 1）；命令表行仍在（第 235 行）；`commands` 42/42；分级与 VM `fatal` 一致 | **closed** |
| **S2** `_md_data_rows` 过滤面扩张 | `_MD_DATA_SKIP` 恢复旧集合；探针确认 `项`/`字段` 数据行保留、无分隔行表头仍识别；`selftest` 全绿、`all` FAIL=0 | **closed** |
| **A1** 失败模式未文档化 | 守卫 + 常驻负样本已到位（实质缓解）；design / architecture-fitness 仍无该失败模式行 | **实质 closed / 文档化挂账** |
| **P3** T04 共享规约 `[x]` | `openspec/specs/fault-derivation/` 仍不存在、INDEX 无行 | 仍挂账（Phase 5） |
| **A2** `high_risk` 过宽 | 正则未变 | 仍挂账（advisory） |
| **A3** ADR §4 N/A | 文件未变 | 仍挂账（advisory） |
| **S3** 死代码 | 第 4012 行、第 4087–4090 行仍在 | 仍挂账（accept） |
| 规则集 revision | `revision` 复算 = `e5bb02328ae8`，两份副本同值；`copies` sha256 一致 | 通过 |
| G3 重过（先证据后冻哈希） | 台账 `G3 / 94c14204d300 / pass / — / 2 / true`；`workpad` 复算每门禁**最新行** PASS；`evidence/verify-all.txt` = `PASS=39 FAIL=0 SKIP=0` | 通过 |
| 三负样本 + 非 strict 样本 | `selftest` 97 行、`❌`=0、exit 0；四条 fault 负样本 + 一条非 strict 样本均在输出中 | 通过 |
| 单一权威 / 无第二定义点 | 命令表 42/42；advisory 12 类与表内 12 项一致；七信号三处逐字一致；新增 Phase 2 fatal 项与既有「范围闭包 / selection / 五门」同属「仅在执行文档清单判 fatal」的既有实践（A7） | 通过（A7 为可选改进） |
| 规约形状 | VM 8×6、R↔V 闭合、DoD 含副本条、无路径/代码块 | 通过 |
| 本报告机械形状 | `python3 scripts/verify.py reports --change topology-fault-derivation` → `PASS`，核对 2 份报告 | 通过 |
