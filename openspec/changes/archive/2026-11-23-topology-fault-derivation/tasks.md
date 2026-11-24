# 任务清单 · topology-fault-derivation

## 0. 前置

- [x] 确认命令表与 fault-derivation 子命令已接线
- [x] 确认 templates §4′/§4″ 已落地

## 任务清单

### T1 模板与指针
- [x] test-strategy 模板 §4′/§4″
- [x] acceptance-samples / execution-contract 指针

### T2 校验器
- [x] check_fault_derivation + ALL_CHECKS + selftest 三负样本
- [x] 非 strict 警告样本（默认 ADVISORY）
- [x] Markdown 表头解析修复（合法表头不误报）

### T3 规则层
- [x] AGENTS advisory / Phase 3 fatal #6
- [x] WORKFLOW 命令表 + Phase 3 检查项
- [x] glossary 三术语

### T4 本 change 产物
- [x] proposal / specs / design / AS / QC / review / workpad
- [x] 运行时 revision 同步
- [x] 先证后冻 G3/G4 → 归档

### Blocking edges

T1 → T2 → T3 → T4（串行；禁止并行派发）
