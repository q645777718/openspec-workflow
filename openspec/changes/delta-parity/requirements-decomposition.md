# Requirements Decomposition: delta-parity

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 增量机器可读 | 操作头声明增/改/删，合并器按头执行，不再靠人 diff 猜 | P0 |
| BP2 | 发布即同步 | `osw ship` 自动合并回主 spec 并登记 INDEX，手工同步成为历史 | P0 |
| BP3 | 合并不猜 | 目标缺失、同名冲突、缺矩阵行一律拒绝发布（fail closed） | P0 |
| BP4 | 零 delta 变更合法 | 纯重构/文档变更声明 skip_specs 即豁免，不被迫编造规格 | P1 |
| BP5 | 存量零迁移 | 39 份主 spec 一份不改（路线 b 承诺），全篇重写型走既有人工路径 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标响应） | 失败策略 |
|----|--------------------|------------------|----------|
| IX1 | change 规约含合法操作头 | ship 在 MANIFEST 之前执行合并 | 合并异常 ⇒ 发布失败，不留 MANIFEST |
| IX2 | MODIFIED/REMOVED 目标在主 spec 不存在 | 拒绝合并并点名缺失项 | fail closed |
| IX3 | ADDED 与主 spec 同名同正文 | 幂等跳过（重复 ship 不重复追加） | no-op |
| IX4 | ADDED 与主 spec 同名不同正文 | 拒绝（提示改用 MODIFIED） | fail closed |
| IX5 | `.openspec.yaml` 声明 skip_specs | 合并与增量校验均豁免 | 声明即作者责任 |
| IX6 | 增量引用不存在的 capability | 自动创建主 spec 骨架（仅 ADDED 时） | 含 MODIFIED/REMOVED 则拒绝 |

## 3. 业务落地映射（强制 · 与构成深度表正交）

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A
- **理由**：不适用——引入新的可执行行为与合并语义
- **触发条件**：—

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|-------------|
| BP1 | 增量机器可读 | 操作头正则识别 + 增量校验分支 | D1 / D2 |
| BP2 | 发布即同步 | ship 在 MANIFEST 前调用合并器 + INDEX 登记 | D4–D6 |
| BP3 | 合并不猜 | MergeError 全分支 fail closed | D8 |
| BP4 | 零 delta 变更合法 | skip_specs 声明豁免 | D3 |
| BP5 | 存量零迁移 | 全篇重写不自动合并 + 增量分支只限 change 目录 | N3 / verify all specs PASS |
