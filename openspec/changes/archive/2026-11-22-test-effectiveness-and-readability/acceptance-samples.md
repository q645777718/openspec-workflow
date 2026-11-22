# Acceptance Samples: test-effectiveness-and-readability

## REQ ↔ AS

| REQ | AS / 判据 |
|-----|-----------|
| REQ-RESULTS | G-TE-1 / B-TE-1 |
| REQ-STRATEGY | G-TE-2 |
| REQ-EVIDENCE | G-TE-3 / B-TE-2 / B-TE-3 |
| REQ-METRICS | G-TE-4 / B-TE-4 |
| REQ-REVIEW | G-TE-5 |
| REQ-WIRE | G-TE-6 / B-TE-5 |

## 双向样本（good / bad）

### G-TE-1（必过）
构造：合规 test-results 汇总+明细；coverage 无 passing 或匹配 pass。  
期望：`test-evidence` PASS。

### B-TE-1（必失败）
构造：coverage 一行 passing，明细无该 ID；`--strict`。  
期望：FAIL。

### G-TE-2
构造：test-strategy 含 §5.1–§5.5。  
期望：质检通过。

### G-TE-3
构造：passing 证据无（示例）且明细匹配。  
期望：coverage + test-evidence PASS。

### B-TE-2
构造：status=in-progress 且 P0 全 planned；`--strict`。  
期望：test-evidence FAIL。

### B-TE-3
构造：passing 证据含（示例）。  
期望：coverage FAIL。

### G-TE-4
构造：五行齐全或整表 N/A:理由。  
期望：quality-metrics PASS。

### B-TE-4
构造：缺 lint 行；`--strict`。  
期望：FAIL。

### G-TE-5
构造：review-report 模板含代码质量度量节。  
期望：节可检索。

### G-TE-6
构造：commands 含 test-evidence 与 quality-metrics。  
期望：commands PASS。

### B-TE-5
构造：从命令表删行（selftest 既有模式）。  
期望：commands FAIL。

## 既有验证项缺口登记

| 验证项 | 触发条件 |
|--------|----------|
| 既有 coverage 空证据 | 下次修改 check_coverage 占位集合时 |
