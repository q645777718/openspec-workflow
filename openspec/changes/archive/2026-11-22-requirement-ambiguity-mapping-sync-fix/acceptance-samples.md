# Acceptance Samples: requirement-ambiguity-mapping-sync-fix

| REQ | 样本 |
|-----|------|
| REQ-INDEX | G-SF-1 / B-SF-1 |
| REQ-STATUS | G-SF-2 |
| REQ-GRADE | G-SF-3 |
| REQ-SAMPLES | G-SF-4 / B-SF-2 / B-SF-3 / B-SF-4 |
| REQ-QC | G-SF-5 |

### G-SF-1
构造：INDEX 含 #19。期望：rg 命中。

### B-SF-1
构造：删清单行。期望：人工核对失败（本收口以存在性为正样本）。

### G-SF-2
构造：status: synced。期望：rg 命中。

### G-SF-3
构造：AM-R1-1 分级 advisory。期望：与正文一致。

### G-SF-4
构造：selftest 含三类新坏样本。期望：全抓住。

### B-SF-2
构造：同类凑数。期望：ambiguity-scan strict FAIL。

### B-SF-3
构造：P0 缺例子。期望：strict FAIL。

### B-SF-4
构造：优雅处理。期望：strict FAIL。

### G-SF-5
构造：QC 含 Mechanical checks 与语义对抗三节。期望：存在。

## seam × 边界类勾选

推导见 test-strategy；本表只落样本。
