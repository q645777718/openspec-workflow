---
name: grill-with-docs
description: >-
  Phase 0 对齐：Intent Pre-Pass 理解用户真实意图，再经一次一问式 grilling 与 domain-modeling
  产出 CONTEXT.md、ADR 与共同理解。适用于 /grill-with-docs、SDD Phase 0、需求对齐、grill with document。
disable-model-invocation: true
---

# Grill with Docs（Phase 0 · Align）

在写 spec 或改代码之前，先把 **意图** 与 **共同理解** 钉死，并同步写入领域文档。

**专家人设**：`~/.cursor/openspec-workflow/agents/product-manager.md` 末尾「🚧 职责边界」——冲突时以边界为准。

**机制术语**：`docs/glossary.md` · **领域术语**：`CONTEXT.md`

## 流程概览

```text
Step 0   Intent Pre-Pass（六维分析 + bucket 分类）
Step 0.5 项目纠错 instinct（可选）
Step 1   Must NOT 负向检查
Step 2   旁路 / ungrillable 处置
Step 3   Grilling（一次一问）+ domain-modeling
Step 4   退出与门禁
```

普通 grill 轮次 **不写** 路由/意图 log。仅用户纠正「判错 / 问偏」时可更新 `.grill-overrides.md`。

---

## Step 0 — Intent Pre-Pass（进入 grilling 前，静默完成）

对用户 **raw idea** 逐项回答（简单任务也 **不跳过**）：

| # | 维度 | 问什么 |
|---|------|--------|
| 1 | **表面诉求** | 用户字面说了什么？ |
| 2 | **隐藏目标** | 真正要的结果？（交付、数据、UX、归属、速度） |
| 3 | **盲区** | 可能没考虑的角度（见 [intent-registry.md](intent-registry.md) 六维盲区清单） |
| 4 | **风险** | 按字面做会出什么问题？ |
| 5 | **成功证明** | 怎么验收？（测试、指标、截图、查询、人工签字） |
| 6 | **范围** | 本轮能否一次 grill 完？是否该建议 `wayfinder` 拆 effort？ |

**输出（内部）**：

- **Intent bucket**（见 [intent-registry.md](intent-registry.md)）
- 若非平凡任务：向用户展示 **1–3 行摘要**，例如：

  ```text
  意图：solution-request（给了 WebSocket 方案，问题待验证）
  风险：未确认推送频率与离线设备行为
  验收：需定义可观测的成功指标
  ```

**歧义时**：只问 **一个** 尖锐问题，并附 **推荐答案**。不要在此步开始 design tree 批量提问。

---

## Step 0.5 — 项目纠错 instinct（可选）

若项目根存在 `.grill-overrides.md`，且其中有与当前请求 **相似** 的 trigger 示例，优先采用其中的 **Correct bucket**。  
匹配方式与 registry 相同（语义相似，**不算** token 分数）。

用户在本轮说「问偏了 / 意图错了 / 不是这个问题」时，在本轮结束前追加一条 instinct 到 `.grill-overrides.md`（格式见 intent-registry 末尾）。**不要**自动改 `intent-registry.md`。

---

## Step 1 — Must NOT 负向检查

对照 [intent-registry.md](intent-registry.md) 的 **Must NOT 反例** 表：

- 是否把 **方案请求** 当成了 **问题已清**？
- 是否把 **bug** 当成了 **Align**？
- 是否 **已有 change / EXECUTION_PLAN 切片** 却从零 grill？
- 是否 **ungrillable** 却准备继续文字纠缠？

命中 Must NOT → 修正 bucket 或改路由（见 Step 2）。

---

## Step 2 — 旁路与 ungrillable

| 条件 | 动作 |
|------|------|
| 明确 bug / 异常 | **停止 Phase 0** → 交 SDD 主 Agent 路由 `diagnosing-bugs` |
| bucket = `ungrillable` | **停止文字纠缠** → `prototype`（一次性原型）或 `blocked` 三段式 brief（缺什么 / 为何阻塞 / 人要做什么） |
| 巨大、多会话、方向不清 | 建议 `wayfinder`，说明原因；征得用户同意后转出 |
| bucket = `resume-change` | 读 `openspec/changes/<name>/` 与 `CONTEXT.md`；只对 **缺口与 drift** grill |
| 已有 spec + QC pass 的 EXECUTION_PLAN 切片 | **不是 Align** → 交 SDD 回 Phase 3 |

---

## Step 3 — Grilling + domain-modeling

### 3.1 加载访谈原语

运行 `/grilling` 的 design tree / frontier 模型。

### 3.2 Phase 0 一次一问（有意 opt-out）

本流水线 **偏离** `grilling` 默认的「一轮问完整条 frontier」：

- **每轮只问一个决策**，格式：

  ```text
  ❓ **Q1** - **<标题>**：<正文，含选项>

  ➡️ <推荐答案>
  ```

- 等用户答复后再问下一个。
- **事实**从环境查（filesystem、代码、工具）；**决策**交用户，**不得自问自答**。
- 每个决策标注：**用户明确选择** / **用户接受推荐**。
- 若连续多轮全部为「接受推荐」，退出前 **必须** 提示用户确认非默认点头。

口径权威：`~/.cursor/openspec-workflow/AGENTS.md`「访谈口径与提问质量」。

### 3.3 并行 domain-modeling

全程启用 `/domain-modeling`：

- 模糊术语 **立即** 写入 `CONTEXT.md`（不批量堆到最后）
- 难回退决策写 `docs/adr/`（按需懒创建目录）
- 用 **具体场景** 压力测试概念边界
- 术语与代码矛盾时，指出并要求用户决策

### 3.4 按 bucket 调整 frontier 优先级

| Bucket | grilling 侧重 |
|--------|----------------|
| `problem-discovery` | 问题陈述、证据、谁/频率/代价、Non-Goals |
| `solution-request` | 「先找问题」——三次「为什么」后再评方案 |
| `scope-boundary` | V1 边界、明确不做、与现有系统交界 |
| `hard-decision` | 选项、取舍、 reversible vs 不可逆 |
| `resume-change` | 仅 open 决策与 spec/CONTEXT 不一致处 |

---

## Step 4 — 退出与门禁

**仅当以下全部满足** 才可结束 Phase 0：

1. design tree **frontier 为空**（无默默假设）
2. Intent bucket 可标记为 **`ready-to-propose`**
3. `CONTEXT.md` / 相关 ADR 已反映本轮决策
4. 用户 **明确确认** 已达共同理解（shared understanding）

**禁止**：用户未确认就进入 Phase 1；在 Phase 0 写完整 spec 或改产品代码。

**出口产物**：

- 更新的 `CONTEXT.md`（及 `docs/glossary.md` 若涉及机制术语）
- `docs/adr/`（仅难回退决策）
- workpad 中的决策标注（明确选择 vs 接受推荐）

**门禁**：Phase 0 出口为 SDD **fatal** 门禁 G0——缺共同理解确认不得 `/opsx-propose`。

---

## 阶段结束汇报（交还 SDD 主 Agent）

```markdown
## 阶段结果
- 完成：Phase 0 — Align
- 专家：product-manager
- Intent bucket：<最终 bucket>
- 产物路径：CONTEXT.md, docs/adr/…
- 裁决：共同理解已确认 / 需继续 grill / blocked / 已转 wayfinder|prototype|diagnosing-bugs
- 建议下一命令：/opsx-propose
```

---

## 参考

| 文件 | 用途 |
|------|------|
| [intent-registry.md](intent-registry.md) | Bucket、Must NOT、盲区清单 |
| [tests/grill-intent-cases.md](tests/grill-intent-cases.md) | 18 条验收用例 |
| `grilling` | design tree / frontier 原语 |
| `domain-modeling` | CONTEXT / ADR 写法 |
| `prototype` | ungrillable 时一次性原型 |

**设计来源**：Intent Pre-Pass 六维与 Must NOT 纪律借意 [SaleemNijim/skill-router](https://github.com/SaleemNijim/skill-router) Phase 0；访谈一次一问、ungrillable、PM 边界以本仓库 OpenSpec 流水线为准。
