# Acceptance Samples: requirement-ambiguity-mapping

## 样本索引

| REQ | 样本 |
|-----|------|
| REQ-SCAN | G-AM-1 / B-AM-1 |
| REQ-EXMAP | G-AM-2 / B-AM-2 |
| REQ-SRC | G-AM-3 / B-AM-3 |
| REQ-RECALL | G-AM-4 / B-AM-4 |
| REQ-WIRE | G-AM-5 / B-AM-5 |

### G-AM-1
构造：本 change clarify 含 §2′≥4 行 ≥2 类。  
期望：ambiguity-scan PASS。

### B-AM-1
构造：删 §2′。  
期望：ambiguity-scan FAIL（selftest）。

### G-AM-2
构造：每个 P0 REQ 在 §2″ 有 WHEN/THEN。  
期望：PASS。

### B-AM-2
构造：P0 无例子（由扫描逻辑覆盖）。  
期望：strict 下 FAIL。

### G-AM-3
构造：来源均 ∈ 四枚举。  
期望：clarify PASS。

### B-AM-3
构造：来源=猜测。  
期望：clarify FAIL（selftest）。

### G-AM-4
构造：§7 漏问与加戏皆在。  
期望：PASS。

### B-AM-4
构造：缺加戏行。  
期望：strict FAIL（selftest）。

### G-AM-5
构造：commands 含 ambiguity-scan。  
期望：commands PASS。

### B-AM-5
构造：命令表删行。  
期望：commands FAIL（既有 selftest）。

## seam × 边界类勾选

推导见 test-strategy；本表只落样本。
