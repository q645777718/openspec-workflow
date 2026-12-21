# 工作台: delta-parity

## 进度

| 阶段 | 状态 | 产物 |
|------|------|------|
| S0 | 完成 | issue.md |
| S1 | 完成 | plan.md |
| S2 | 完成 | design.md |
| S3 | 待跑 | review.md |
| S4 | 待跑 | checks.json |
| S5 | 待跑 | verdict.json |
| S6 | 待跑 | MANIFEST.json |

## 决策记录

- **路线 b（方言共存）**：增量层用上游操作头，主 spec 保持本地 R + V-ID 方言。理由：39 份存量零迁移，保留逐条覆盖核对强项。
- **合并前置 MANIFEST**：ship 在任何发布写入之前执行合并；失败即发布失败，不留半成品。
- **fail closed**：MODIFIED/REMOVED 目标缺失、ADDED 同名冲突、缺 V-ID 行一律拒绝，不猜。
- **全篇重写不自动合并**：兼容存量 change 与手工同步路径（N3：存量零迁移承诺）。
- **skip_specs 合法豁免**：纯重构/文档变更零 delta，声明即作者责任。

## 已知边界

- 合并器不做语义冲突检测（同名内容矛盾留给冷评审/人工）。
- 增量语法与主 spec 方言不同（翻译规则在 design §关键设计），作者须按模板写。
- `verify.py specs` 的主规约锚定检查对全篇重写型 change 规约不变。

## 申报（删除 / 改名）

无。
