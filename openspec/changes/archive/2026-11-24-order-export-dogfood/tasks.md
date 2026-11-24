# 任务清单 · order-export-dogfood

## 0. 前置

- [x] 样例文档已复制为真实 change
- [x] 四判据命令可用（42/42）

## 任务清单

### T01 参考实现
- [x] 筛选/租户隔离
- [x] 固定列/未知列
- [x] BOM/公式转义
- [x] PII 权限
- [x] 容量/超时
- [x] 状态版本单调
- [x] 并发信号量
- [x] 审计脱敏

### T02 测试与变异
- [x] 19 个 unittest
- [x] 定向变异脚本与红证据

### T03 四判据与证据
- [x] ambiguity-scan PASS
- [x] selection-order PASS
- [x] fault-derivation PASS
- [x] implement-trace PASS
- [x] 全量证据落盘

### T04 文档与样例同步
- [x] README 命令与最近变更
- [x] 样例 §4′/§4″ 与 coverage 更新

### Blocking edges

T01 → T02 → T03 → T04（串行；禁止并行派发）
