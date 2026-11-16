# Acceptance Samples: human-readable-spec-layer

## 等价类映射（摘要）

见 `equivalence-inventory.md`。本 change 为规则集形状核对，运行时边界类 **N/A**。

## 样本集

### G-HB-R1-1（必过）

- **给定**：活动 change 含 design 与五节非空 human-brief；模板齐全  
- **当**：`python3 scripts/verify.py human-brief`  
- **则**：PASS  

### B-HB-R1-1（必失败）

- **给定**：暂时清空 human-brief「一句话问题」正文为占位  
- **当**：同上命令  
- **则**：FAIL（空节）  

### G-HB-R2-1（必过）

- **给定**：proposal/design/tasks 模板含「扫读摘要」  
- **当**：同上  
- **则**：PASS（模板行 OK）  

### B-HB-R2-1（必失败）

- **给定**：临时删除 templates/tasks.md 中「扫读摘要」标题  
- **当**：同上  
- **则**：FAIL  

## 闭环 hop 证据

**N/A + 理由**：无跨 seam 业务运行时；闭环以 verify 种红种绿代替。
