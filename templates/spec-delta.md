# Spec Delta 模板（上游对齐 · 路线 b 方言共存）

> 本模板约束 **change 增量**（`openspec/changes/<name>/specs/<capability>/spec.md`）。
> 主 spec（`openspec/specs/<capability>/spec.md`）保持本地 R + V-ID 方言，不改。
> `osw ship` 在 MANIFEST 之前按操作头自动合并；合并被拒 ⇒ 发布被拒。

## 语法契约

1. 只认三种严格操作头（大小写敏感）：`## ADDED Requirements` / `## MODIFIED Requirements` / `## REMOVED Requirements`。
2. 每个操作头下至少一条 `### Requirement: <标题>`；标题是合并的匹配键（与主 spec `### R<n> <标题>` 的标题部分比对，空白归一）。
3. 每条 Requirement **必须** ≥1 个 `#### Scenario:` 块（WHEN/THEN），**或** ≥1 行矩阵表格行（`| \`<prefix>-R{}-<序号>\` | … | … | R{} | fatal/advisory |`，`R{}` 为占位符，ADDED 合并时自动落号）。
4. ADDED：主 spec 同名已存在 ⇒ 拒绝（如为修改请用 MODIFIED）；合并时自动分配下一个 R 号。
5. MODIFIED：主 spec 同名不存在 ⇒ 拒绝；保留原 R 号，正文整段替换。
6. REMOVED：主 spec 同名不存在 ⇒ 拒绝；该 R 号的矩阵行一并删除。
7. 纯重构/工具/文档类变更（零 delta）：在 change 的 `.openspec.yaml` 写 `skip_specs: true`。
8. 全篇重写（不带操作头）**不自动合并**——兼容存量 change，走人工同步 + INDEX 登记。

## ADDED Requirements

### Requirement: <新需求标题，一句话>

<需求正文，描述系统 SHALL 什么行为。>

#### Scenario: <场景名>
- **WHEN** <条件>
- **THEN** <预期结果>

<!-- ADDED 必须自带矩阵行（R 号用 R{} 占位），否则合并后主 spec R↔V 覆盖变红 -->

| `<前缀>-R{}-1` | <验证方式> | <输入> | <预期> | R{} | fatal |

## MODIFIED Requirements

### Requirement: <主 spec 已有标题>

<替换后的完整正文；保留原有 R 号。>

#### Scenario: <场景名>
- **WHEN** …
- **THEN** …

## REMOVED Requirements

### Requirement: <主 spec 已有标题>

<!-- 正文可省略；主 spec 对应 R 段与矩阵行一并删除 -->
