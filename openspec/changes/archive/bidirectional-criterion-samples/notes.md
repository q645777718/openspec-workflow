# 变更记录：bidirectional-criterion-samples（轻量路径）

**日期**：2026-09-19
**执行路径**：**轻量路径**（不启动门禁）
**依据提案**：[`proposal.md`](proposal.md)

---

## 一、轻量路径的偏离声明（**本次更重，必读**）

前两次轻量路径改的是**规则层文档与模板**；**本次改的是「规约集」本身** —— 即**门禁的判据来源**。

**含义**：标准自身的变更**未经任何独立裁判**（无 `G2` 质检、无 Phase 4 双轴审查、无门禁记录行、无基准哈希）。这是一个**比前两次更强的偏离**，如实记录，不粉饰。

**缓解与替代**：

1. 本次给校验器新增了 `specs` 检查（规约集结构 + `R↔V` 覆盖差集双向为空），使规约改动**可复跑核对**（而非一次性人工命令）。
2. 新增 3 条 selftest 用例，证明该检查**能抓到**对应破坏。
3. `docs/glossary.md` 是新纪律的权威术语落点，已同步新增条目。

**仍未消除的**：没有第三方审查者对"R7 这条纪律本身是否合理 / 范围是否恰当 / 祖父条款是否会腐烂"作出独立判断。**建议**：下一次改动本 capability 的 change **应当走完整流水线**，由 Phase 2 质检对 R7 的适用性作出裁判。

## 二、改动清单

| # | 文件 | 改动 |
|---|------|------|
| 1 | `openspec/changes/bidirectional-criterion-samples/specs/gate-quality/spec.md` | **新增 delta 规约**：R7（判据的样本自证）+ AC10 + DoD 条目 + Test Strategy 第 5 项 + `### 双向样本（good / bad）` 小节 + `V2-R7-1` / `V2-R7-2` 两行 |
| 2 | `openspec/specs/gate-quality/spec.md` | **同步共享规约**（与 delta 仅差 frontmatter 的 `status` 一行） |
| 3 | `WORKFLOW.md` | Phase 2 检查项新增**第 5 个 fatal 项**（双向样本齐备且既有缺口已登记），含 4 条子判据 |
| 4 | `AGENTS.md` | 门禁分级段「四项机械核对项」→「**五项**」，并写明第 ⑤ 项的来源（`gate-quality` R7）与触发范围 |
| 5 | `docs/glossary.md` | 新增术语 **双向样本（good / bad）**，含 `_Avoid_`（并显式区分它≠反例演练） |
| 6 | `scripts/verify.py` | 新增 `specs` 检查（章节行首锚定 / 六列 / ID 方案 / 分级域 / `-X-` 必 advisory / R↔V 双向差集）+ 3 条 selftest 用例 + 更清楚的"标记无法解析"报错 |
| 7 | `openspec/specs/INDEX.md` | 登记本次同步（更新 1：`gate-quality`）+ 更新其来源 change 与内容指纹 |
| 8 | 两份运行时副本（仓库外） | 派生标记 `revision`：`c50df38e4d45` → `37ab7aa69b02`（**改动前已备份**） |
| 9 | `openspec/changes/bidirectional-criterion-samples/` | 本变更记录 |

**刻意未改**：`.opencode/skills/**`、`.opencode/agents/**`、`openspec/config.yaml`、其余 4 份规约的内容。

## 三、R7 的设计要点（含为何不追溯）

| 设计点 | 取值 | 理由 |
|--------|------|------|
| 触发范围 | **本次 change 中新增或被修改的验证项** | 全量追溯需约 70 个样本（35 fatal 行 × 2），对文档型工作流属过度工程，与「Simplicity is a project constraint」相抵 |
| 既有验证项 | **不追溯，但显式登记**（数量 + **触发条件 = 其下次被修改**） | 没有触发条件的登记会腐烂（"以后再说"→"永远不做"）；`B-V2-R7-2` 样本**正是**这个失效形态 |
| 样本格式 | `G-<验证项 ID>`（必过）/ `B-<验证项 ID>`（必失败），须含**可复造的构造说明** | 使第三方能照做复跑；只给结论不给构造方式等于没有样本 |
| 与"反例演练"的关系 | **保留**反例演练（它是 bad 侧来源），**新增**对偶的 good 侧 | 避免把已有机制改名冒充新机制 |
| 首个合规实例 | **本规约自身** | 纪律必须自己能过；`V2-R7-1` / `V2-R7-2` 已给出 4 个样本 |

**本 capability 的既有缺口（已登记在规约内）**：**11** 个验证项（`V2-R1-1` … `V2-R6-1` 与 `V2-X-1`）尚无双向样本，触发条件 = 其下次被修改。

## 四、自检证据（可复跑）

### `python3 scripts/verify.py all`

```
  ✅ revision: PASS     复算 37ab7aa69b02 == 两份副本派生标记
  ✅ copies: PASS       两份副本 sha256 同为 8100c88f6f194bd6…
  ✅ skills: PASS       基线 60 文件 / 当前 60 文件（技能库字节级零改动）
  ✅ experts: PASS      12/12（五类句；变体 4/1/2/1/2 种）
  ✅ skill-count: PASS  扫描 5 个文件，清单外命中 0
  ✅ specs: PASS        检查 6 份规约（5 共享 + 1 delta，不含归档）
✅ 6/6 通过
```

`specs` 检查是本次新增，覆盖：`## Validation Matrix` / `## Definition of Done` **行首锚定各恰好 1 次**、矩阵**六列齐备**、ID 方案与全 change 内唯一、分级 ∈ {fatal, advisory}、`-X-` 行必为 advisory、**R↔V 覆盖差集双向为空**。

### `python3 scripts/verify.py selftest`

```
✅ selftest 好样本全过（6 项检查）
✅ selftest 抓住：破坏台账写入权整行 → experts 必须失败
✅ selftest 抓住：移除『不适用』文件的义务归属句 → experts 必须失败
✅ selftest 抓住：插入清单外技能计数 → skill-count 必须失败
✅ selftest 抓住：改动技能库一个字节 → skills 必须失败
✅ selftest 抓住：篡改副本派生标记 → revision 必须失败
✅ selftest 抓住：抹掉副本标记的反引号（格式不符）→ revision 必须失败   ← 本次新增
✅ selftest 抓住：让两份副本不一致 → copies 必须失败
✅ selftest 抓住：让某 Requirement 失去唯一验证行 → specs 必须失败      ← 本次新增
✅ selftest 抓住：破坏章节行首锚定 → specs 必须失败                    ← 本次新增
```

### ⚠️ 本次执行中我犯的一个错误（如实记录）

同步副本时我用了这段命令：

```
OLD=$(grep -o 'revision` = `[a-f0-9]*`' … | sed 's/.*= //')     # ⇒ OLD 含反引号
sed -i '' "s/$OLD/$NEW/g" "$f"                                   # ⇒ OLD 的反引号**进入了 sed 模式**
NEW=37ab7aa69b02（不含反引号）
```

结果：副本里 revision 值两侧的**反引号被吃掉**（文件少 2 字节），校验器的标记正则再也匹配不上 ⇒ 报 `None` → **FAIL**。

- **是谁发现的**：`verify.py` 的 `revision` 检查（它报 `派生标记 None ≠ 复算值`）。
- **如何恢复**：从**改动前一刻的备份** `/tmp/sdd-runtime-backup-20260919-003416/` 恢复，改用 Python（正则整组替换，反引号一并写入）重做。
- **固化**：已把该失效形态加为 selftest 用例（"抹掉副本标记的反引号 → revision 必须失败"），并把报错改为"派生标记**无法解析**（缺标记，或反引号/格式不符）"，使同类问题一眼可辨。

> 这次失误本身说明两件事：**① 备份要在改动前一刻做**（我做的是 `cp -p`，从建到用不到 1 分钟）；**② 检查器报 `None` 而不是"通过"**，正是"宁严勿宽"的好处 —— 若它把无法解析的标记当作"没标记、跳过"，这次损坏会**静默留在两个运行时入口里**。

### `revision` 与副本

| 项 | 值 |
|---|---|
| 关键文档集 | `AGENTS.md` + `WORKFLOW.md` + `docs/glossary.md` |
| 新 `revision` | **`37ab7aa69b02`**（旧值 `c50df38e4d45`） |
| 两份副本 sha256 | `8100c88f6f194bd69c6cdd8533e6a648304cc7a4a35e8fca942bce1e4139ffa1`（**两份相同**） |
| 备份位置 | `/tmp/sdd-runtime-backup-20260919-003416/` |

**回滚命令**：

```bash
cp /tmp/sdd-runtime-backup-20260919-003416/zcode/SKILL.md  ~/.zcode/skills/sdd/SKILL.md
cp /tmp/sdd-runtime-backup-20260919-003416/agents/SKILL.md ~/.agents/skills/sdd/SKILL.md
```

## 五、遗留（如实列出）

1. **R7 的祖父条款会长期存在**：11 个既有验证项无双向样本。触发条件已写明（"其下次被修改"），但**触发依赖人记得** —— 建议下一 change 在 `V2-R7-2` 的判据里补一条"每次 G2 质检时核对数量是否下降"，否则这条登记本身也会腐烂（**讽刺的是，这正是 R7 想防的失效形态**）。
2. **样本的构造说明可能写出文件路径**，与 `V2-R5-1`（规约集无路径）存在张力。本次以"用角色名与状态构造"规避，但**尚无机械判据** —— 未列入本次范围。
3. **`G-` / `B-` 样本目前无机械核对**：`specs` 检查只核对矩阵结构与 R↔V，**不核对样本是否成对存在**（因为样本格式需先经人工实践检验）。建议确认格式稳定后，在 `verify.py` 增加 `samples` 检查。
4. **`specs` 检查的扫描范围不含归档**：归档规约是只读历史，故意排除（否则历史规约的旧格式会长期报错）。这意味着 **R7 之前落成的规约不受本检查约束** —— 与祖父条款一致，但值得知晓。
5. **`status` 取值仍未收口**：`synced` 是自造值，技能族未定义（`INDEX.md` 已记为观察项，本次沿用）。
6. **轻量路径第 3 次**：三次累计（`grilling-quality-hardening` / `reproducible-verification` / 本次），且本次最深。**建议下一次触及规约集的改动走完整流水线** —— 否则"标准可以被无裁判地修改"会成为事实上的惯例。
