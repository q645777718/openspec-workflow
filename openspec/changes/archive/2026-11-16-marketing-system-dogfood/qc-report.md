# QC Report: marketing-system-dogfood

**Change**: `marketing-system-dogfood`  
**结论**: `pass`  
**返工模式**: `—`  
**attempt**: `1`  
**审查者角色**: `project-manager-senior`（只审不修）  
**isolation**: `degraded`（用户授权同会话一路归档）  
**被审产物集**: specs + contract + design + AS + 清单 + 攻击 + brief + constituent-depth

## 结论

**结论**：pass  
**依据**：狗粮范围未越界；构成深度三态可证伪；不同步共享规约已写入 DoD。

## Mechanical checks

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass |
| Definition of Done | pass（含不同步共享规约 / 不入根 CONTEXT） |
| R↔V 覆盖 | pass |
| 规约无路径/代码片段 | pass |
| 双向样本 G/B | pass |
| 边界类 R↔E | advisory N/A（无运行时 seam；样本覆盖非法状态） |
| 可证伪证据 | pass（evidence/falsifiability-constituent-depth.md） |
| 等价类清单映射 | pass |
| 对抗清单与角色分离 | pass（degraded 声明） |
| 对抗关闭 | pass |
| 活库勾选 | pass（N/A+理由） |
| 人读摘要形状 | pass（`verify.py human-brief`） |
| 构成深度表存在或合法整表 N/A | pass |
| 构成深度种子层与取值纪律 | pass |
| 构成深度 deep 映射完备 | pass |
| 术语入表 | advisory：故意不入根 CONTEXT（Q4） |
| 人读文笔 | advisory pass |
| 样本密度 | advisory 可接受 |

### 构成深度证据

```text
$ python3 scripts/verify.py constituent-depth
✅ constituent-depth: PASS（核 8 行）
```

## 语义对抗

### 1. 一致性
- 假装产品与 Non-Goals（不真发）一致。

### 2. 可测性
- 深度门禁种红已覆盖空心 deep。

### 3. 范围漂移
- Finding：同步共享规约 — DoD/T04 显式禁止。

## Limitations

- isolation=degraded；无业务代码可审。
