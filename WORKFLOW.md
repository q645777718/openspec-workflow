# OpenSpec Workflow — 完整执行流程（增强版）

集成 Matt Pocock Skills 的 6 阶段多 Agent Pipeline。

```
Phase 0        Phase 1        Phase 2        Phase 3        Phase 4        Phase 5
───────        ───────        ───────        ───────        ───────        ───────
对齐    ──►   设计+规约 ──►   方案质检 ──►   实现    ──►   审查    ──►   归档+同步
 │              │              │              │              │              │
 ▼              ▼              ▼              ▼              ▼              ▼
grill-      need-         plan-qc       tdd           code-         openspec-
with-docs   explorer                    (seam-first)  review        archive
+           +                            +             (双轴)        +
domain-     spec-         ─────────▶     build-        ─────────▶    openspec-
modeling    writer                       executor      diagnosing-  sync-specs
            +                                            bugs
            codebase-
            design
            +
            contract-
            builder
```

---

## Phase 0: 对齐 (Alignment)

**触发**: 新变更需求到达

**Agent**: `general-purpose`

**Skills**: `grill-with-docs` + `domain-modeling`

### 执行步骤

```
① 加载 grill-with-docs skill
② 一次一个问题，走遍决策树
   ├─ 事实从环境找（代码、文档、配置）
   └─ 决策问用户（提供推荐答案）
③ 用户用模糊术语
   ├─ domain-modeling 介入 → 精确定义
   └─ 立即写入 CONTEXT.md（不批量处理）
④ 遇到难回退决策 → 检查 3 条件：
   ① 回退成本高？② 不读上下文看不懂？③ 有真实权衡？
   都满足 → 创建 ADR
⑤ 用具体场景压力测试概念边界
⑥ 用户确认 shared understanding
```

### 产出
- `CONTEXT.md` — 领域术语表（更新）
- `docs/adr/` — 架构决策记录（按需）
- **确认**: 用户确认已达成共同理解

### 进入下一阶段条件
- [ ] CONTEXT.md 已更新
- [ ] ADR 已记录（如需）
- [ ] 用户确认

---

## Phase 1: 设计 & 规约 (Design & Spec)

**触发**: Phase 0 完成（需求已对齐）

**Agent**: `architect-agent`

**Skills**: `need-explorer` + `codebase-design` + `spec-writer` + `contract-builder`

### 执行步骤

```
① need-explorer — 分析需求 vs 现有代码库
② codebase-design — 模块接口设计：
   ├─ 确定 Seam（接缝位置）
   ├─ 应用删除测试（验证模块深度）
   ├─ 依赖注入（不在内部创建依赖）
   ├─ 返回结果（不产生副作用）
   └─ 小接口面积
③ spec-writer — 写规约文档
④ contract-builder — 生成执行契约
```

### 产出
- `openspec/changes/{name}/specs/` — 规约
- `openspec/changes/{name}/execution-contract` — 契约

### 质量要求
- 使用 CONTEXT.md 词汇表
- 不要含具体文件路径或代码片段
- 模块接口必须明确 seam 位置

---

## Phase 2: 方案质检 (Plan QC)

**触发**: Spec + Contract 就绪

**Agent**: `plan-qc-agent`

**Skill**: `plan-qc`

### 检查项

```
□ Spec 完整性（是否覆盖所有需求？）
□ Spec 一致性（术语前后一致？）
□ 可测试性（spec 中的功能是否可以验证？）
□ Contract 中的 seam 是否正确？
□ 范围是否合理（不多不少？）
□ 术语与 CONTEXT.md 一致？
□ 设计决策不违反现有 ADR？
```

### 产出
- 质检报告（通过 / 需修改 / 拒绝）

### 路由
- **通过** → Phase 3
- **需修改** → 退回 Phase 1
- **拒绝** → 退回 Phase 0

---

## Phase 3: 实现 (Implementation)

**触发**: QC 通过

**Agent**: `senior-engineer`

**Skills**: `tdd` + `build-executor`

### 执行步骤

```
① 加载 tdd skill — seam-first 方法：
   ├─ 确认 seam 位置（与 Phase 1 一致）
   ├─ 先写失败测试（red）
   ├─ 写刚好够的代码让它通过（green）
   └─ 一次一个垂直切片（非水平切片）

   测试纪律：
   ├─ 禁止循环断言（expect(add(a,b)).toBe(a+b)）
   ├─ 禁止水平切片（先写所有测试再实现）
   ├─ 禁止测试私有方法
   ├─ 禁止测实现细节
   └─ 通过 seam（public interface）测试

② build-executor — 集成构建
③ 定期跑 typecheck，最后跑全量测试
④ 提交到当前分支
```

### 产出
- 实现代码
- 测试代码
- 提交记录

### 进入下一阶段条件
- [ ] 全部测试通过（green）
- [ ] 测试通过 seam 验证外部行为
- [ ] 无测试污染（实现耦合、循环断言、水平切片）
- [ ] 已提交

---

## Phase 4: 审查 (Code Review)

**触发**: Phase 3 提交完成

**Agent**: `senior-test-engineer`

**Skills**: `code-review` + `diagnosing-bugs`（按需）

### 执行步骤

```
① 加载 code-review skill — 双轴并行审查：

   Standards 轴（sub-agent A）     Spec 轴（sub-agent B）
   ┌──────────────────────────┐   ┌──────────────────────────┐
   │ • 编码规范检查            │   │ • 规约符合度检查          │
   │ • 12 种坏味道检测：       │   │ • 遗漏功能检测            │
   │   - Mysterious Name      │   │ • Scope creep 检测        │
   │   - Feature Envy         │   │ • 实现错误检测            │
   │   - Data Clumps          │   │ └── "规约要求 X，          │
   │   - Primitive Obsession  │   │    但实现了 Y"             │
   │   - Shotgun Surgery      │   │                          │
   │   - Duplicated Code      │   │                          │
   │   - … (共 12 项)         │   │                          │
   └──────────┬───────────────┘   └──────────┬───────────────┘
              │                              │
              ▼                              ▼
     ┌──────────────────────────────────────────┐
     │          汇总报告（不合并）                │
     │  两个轴独立呈现，不取交集                  │
     └──────────────────────────────────────────┘

② 发现 bug → 加载 diagnosing-bugs skill：
   Phase 1: 构建反馈循环（pass/fail 信号）
   Phase 2: 复现 + 最小化
   Phase 3: 3-5 个可证伪假设
   Phase 4: 验证
   Phase 5: 修复 + 回归测试（在正确 seam）
   Phase 6: 清理 + 后事分析
```

### 产出
- 审查报告（双轴）

### 路由
- **通过** → Phase 5
- **需修复** → 退回 Phase 3

---

## Phase 5: 归档 & 同步 (Archive & Sync)

**触发**: 审查通过

**Agent**: `general-purpose`

**Skills**: `openspec-archive-change` + `openspec-sync-specs`

### 执行步骤

```
① 加载 openspec-archive-change
   └─ change/{name}/ → changes/archive/{name}/
② 加载 openspec-sync-specs
   └─ 本地 specs/ ↔ 远端同步
③ 更新进度记录
```

### 产出
- `openspec/changes/archive/{name}/` — 只读归档
- specs/ 已同步

---

## 独立流程

### 架构健康检查

**触发**: 定期（每周/大版本前）或手动

**Agent**: `general-purpose`

**Skill**: `improve-codebase-architecture`

```
① git log --oneline 扫描热点
② 有机探索（删除测试、深度评估）
③ 生成 HTML 报告（存在 $TMPDIR）
   ├─ 每个候选：文件/问题/方案/收益
   ├─ Before/After 可视化
   └─ 推荐强度（Strong/Worth/Speculative）
④ 用户选候选 → grilling + domain-modeling 细化
⑤ 产出 → 新 change proposal → Phase 0
```

### 调试

**触发**: 出 bug 时（不绑定 pipeline）

**Agent**: `senior-test-engineer` / `general-purpose`

**Skill**: `diagnosing-bugs`

```
6 阶段循环：反馈循环 → 复现 → 假设 → 验证 → 修复 → 清理
后事分析 → 架构问题交给 improve-codebase-architecture
```

---

## 快速开始

### 安装技能

```bash
npx skills@latest add mattpocock/skills --yes
```

### 配置

```bash
# 运行一次初始化配置
/setup-matt-pocock-skills
```

### 执行一次变更

```bash
# Phase 0: 对齐
/grill-with-docs "我想要实现..."

# Phase 1: 设计 + 规约
opsx-propose "my-change"

# Phase 2: 方案质检（architect-agent 内自动调用）

# Phase 3: 实现
opsx-apply "my-change"

# Phase 4: 审查
/code-review

# Phase 5: 归档
opsx-archive "my-change"
```

### 架构体检

```bash
# 定期执行
/improve-codebase-architecture
```
