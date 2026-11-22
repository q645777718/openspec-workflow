---
capability: gate-quality
change: implementation-depth-adjudication
status: spec'd
---

# 规约增量：gate-quality ← 构成深度接线

> 本文件为 **delta**：只增列与 `implementation-depth` 的接线要求；不复制构成深度类目正文。

## Requirements

### R10 Phase 2 / Phase 3 必须承接构成深度核对

Phase 2 质检核对清单**必须**增列下列 **fatal** 项（定义见 `implementation-depth`）：

1. 构成深度表存在或合法整表 N/A  
2. 种子层与深度取值纪律（含 shallow 升级触发）  
3. deep 层 Validation Matrix / Definition of Done 映射完备  

Phase 3 出口核对清单**必须**增列 **fatal**：deep 层证据落点形状核对通过。

纪律：清单正文属执行文档操作；本条只声明**必须**增列且为 fatal。

## Acceptance Criteria

- **AC-R10**：Phase 2/3 与规则文档可检索到上述构成深度核对项且标 fatal。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|----------|--------|----------|----------|-----------------|------|
| V2-R10-1 | 构成深度接线入清单 | 文档核对 | 关键词存在且 fatal | Phase 2 | fatal |

## Definition of Done

- [ ] V2-R10-1 通过
- [ ] 与 `implementation-depth` DoD 引用一致
- [ ] 运行时副本已同步，且其派生标记的 revision 已更新

### 双向样本（good / bad）

- **G-V2-R10-1**：清单含构成深度表/映射/证据形状 fatal 项 → 通过。
- **B-V2-R10-1**：删去「构成深度表」核对项 → 不通过。
