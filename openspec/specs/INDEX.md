# 共享规约索引（openspec/specs/INDEX.md）

> 本目录是**共享规约目录** —— Phase 5 的同步目标，与 Phase 1 的**变更局部规约目录**（`openspec/changes/{name}/specs/`）是**两个不同的落点**（配置清单分开声明）。
> 本文件是该目录的**索引**：只登记「有哪些 capability、从哪个 change 同步而来、同步时点与内容指纹」，**不承载任何 change 的运行状态**。
> **状态权威落点 = 各 change 的 workpad（台账）**；本文件与 workpad 冲突时，一律以 workpad 为准。

## 同步记录

| change | 归档路径 | 同步时间 | 新增 | 更新 | 标注（deprecated） | 冲突 | 结果 |
|--------|----------|----------|------|------|--------------------|------|------|
| `symphony-design-adoption` | `openspec/changes/archive/symphony-design-adoption/` | 2026-09-15T00:24+08:00 | 5 | 0 | 0 | **无** | 已同步 |
| `bidirectional-criterion-samples` | `openspec/changes/archive/bidirectional-criterion-samples/` | 2026-09-19T02:20+08:00 | 0 | **1**（`gate-quality` 新增 R7） | 0 | **无** | 已同步 |

合并策略按 `openspec-sync-specs` 技能：**新增能力 → 追加** / 更新能力 → diff 合并 / 废弃能力 → 标注不删除。
本次为**首个 change**（主规约目录此前不存在）⇒ 5 个 capability 全部按「**新增能力 → 追加**」写入，无 diff 合并、无废弃标注。

## capability 清单

| # | capability | 规约文件 | frontmatter `status` | 来源 change | sha256（前 12 位） |
|---|-----------|----------|----------------------|-------------|--------------------|
| 1 | `state-machine-semantics` | `openspec/specs/state-machine-semantics/spec.md` | `synced` | `symphony-design-adoption` | `df9d10c48a17` |
| 2 | `gate-quality` | `openspec/specs/gate-quality/spec.md` | `synced` | `symphony-design-adoption` → **`bidirectional-criterion-samples`**（最近一次同步） | `73d29afe7193` |
| 3 | `progress-observability` | `openspec/specs/progress-observability/spec.md` | `synced` | `symphony-design-adoption` | `63f6cb1194db` |
| 4 | `doc-config-governance` | `openspec/specs/doc-config-governance/spec.md` | `synced` | `symphony-design-adoption` | `5cbe2e428c04` |
| 5 | `glossary-and-contract-precedence` | `openspec/specs/glossary-and-contract-precedence/spec.md` | `synced` | `symphony-design-adoption` | `b28be4c2c6e9` |

## 说明

- **frontmatter 保留原值**：各规约的 `capability` 与 `change` 字段原样保留（`change` 指向其来源 change，供追溯）；仅 `status` 由 `spec'd` 更新为 `synced`（已同步）。
- **`status` 取值约定**：技能族（`openspec-propose` / `openspec-apply-change` / `openspec-archive-change` / `openspec-sync-specs`）只定义了 `proposed` / `designed`（变更清单）、`spec'd`（变更局部规约）与 `archived`（变更清单）三处取值，**未定义**写入主规约目录后的取值；本目录采用 `synced` 作为「已同步到共享规约目录」的标记，**取值待后续 change 或规则层收口**（已作为观察项上报）。
- **只读语义**：change 归档后其目录为**只读**；本目录中的规约以**合并**方式承接（追加 / diff 合并），不是对已归档 spec 的改写。若需修订，须由新的 change 提案承接，不得就地改写已归档语义。
- **内容指纹**：上表 sha256 为该文件**同步落盘时**的内容哈希（全 64 位见 `shasum -a 256 openspec/specs/*/spec.md`），用于后续 change 的 drift / 一致性核对。
