---
status: accepted
date: 2026-09-14
---

# 流水线自身词汇表放在 docs/glossary.md，不写入 CONTEXT.md

**背景**：本 change 引入一批新概念（workpad / preflight / reconcile-before-dispatch / drift / blocked / attempt /
gate fatal-advisory）。它们需要权威定义，否则每个专家会各自造词。
但 `CONTEXT.md` 在本仓库中是**给目标项目用的模板** —— 它的领域术语表内容是占位符「_(你的领域在这里)_（Phase 0 对齐时填充）」，
并且它会被复制到目标项目作为对方的起点词汇表。把流水线自己的机制词写进去，会让目标项目继承一批与它无关的术语，
同时让本仓库的 Phase 0 在对齐时读到"关于流水线内部机制"的词汇表而不是目标领域词汇。
另一层约束来自 `.opencode/skills/domain-modeling/CONTEXT-FORMAT.md`：其中明确要求
"Only include terms specific to this project's context"，且一般编程概念不属于此处 ——
把流水线机制词塞进目标项目词汇表同时违反这两条。

**决策**：新建 `docs/glossary.md`，作为**流水线自身词汇的唯一权威落点**；`CONTEXT.md` 保持不动，继续充当目标项目模板。
切分规则：

- **本次 change 引入的流水线机制术语** → `docs/glossary.md`
- **目标项目的领域术语** → `CONTEXT.md`（由 Phase 0 的 `product-manager` 按既有纪律即时写入）

`docs/glossary.md` 顶部写明这条切分规则与 `CONTEXT.md` 的分工，使两者不会被混用。

**后果**

- 正面：`CONTEXT.md` 保持纯模板 —— 目标项目复制它时不会继承流水线内部机制词；本仓库 Phase 0 读到的仍是干净的领域占位符。
- 正面：流水线词汇有了单一可 grep 的落点，专家在 spec/报告中可直接引用定义，避免各阶段造同义词。
- 正面：词汇表的更新与目标项目领域建模解耦 —— 改流水线术语不会污染目标项目的共同语言。
- 负面：出现了**第二个词汇表位置**，存在"术语写错文件"的真实风险。缓解：`docs/glossary.md` 顶部写切分规则，并在 `AGENTS.md` 配置入口处指向它（Phase 3 落地）。
- 负面：新人在 `CONTEXT.md` 里找不到流水线术语，需要一次跳转。接受：把入口放在 `AGENTS.md`（权威"谁做什么"文档），比让模板被污染更划算。
- 负面：词汇表本身不受任何门禁保护，可能随时间变成废纸。缓解：把"新引入的流水线术语是否已进 `docs/glossary.md`"列为 Phase 1 的 advisory 检查项（属 B3 Validation Matrix 的一部分）。

**被否方案**

- *写入 `CONTEXT.md`*：污染目标项目模板，且违反 `CONTEXT-FORMAT.md` 的"只收本项目 context 独有术语"规则 —— 模板的 context 是"占位符"，不是"本流水线"。
- *在 `AGENTS.md` 内增设词汇章节*：`AGENTS.md` 的权威范围被 ADR-0003 定为"路由 + 规则"，塞入几十条术语定义会把它变成混杂文档，且每次加术语都要改动高流量的权威文档。
- *不定义词汇，各阶段按上下文理解*：本 change 引入 8 个以上新概念，且它们要在 12 个专家文件的边界段中被反复引用 —— 无权威定义必然分叉（P4/P8 类问题已在文档中真实发生）。
