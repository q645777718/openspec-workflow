# 任务清单 · verify-summary-not-evaluated

## 0. 前置

- [x] 用户修复指令已编号化（X1–X9）
- [x] 现有 42 条子命令基线已确认

## 任务清单

### T01 汇总三态与退出码
- [x] 分组三态 `_segment`
- [x] 退出码 `exit_code`（0/1/2，FAIL 优先）
- [x] 文本与 JSON 共用判定
- [x] 空闲态业务检查收敛为 SKIP

### T02 量具自证
- [x] 空组 / 全 SKIP / FAIL / 全空夹具
- [x] JSON 对齐断言
- [x] 定向变异脚本

### T03 文档与副本
- [x] 规则文档 / 执行文档 / 词汇表 / 引导文档
- [x] 运行时副本 revision 同步

### T04 证据与命令表守卫
- [x] 活动态 `all` 证据
- [x] 干净态 `all` 证据（退出 2）
- [x] `commands` 42/42

### Blocking edges

T01 → T02 → T03 → T04（串行；禁止并行派发）
