# Architecture: verify-json-summary

**Change**: `verify-json-summary`
**Owner**: engineering-software-architect
**范围权威**: clarify 方向锚 + 决策账本

## 1. Context / Container（C4）

CI 脚本 → `verify.py`（单进程 CLI）→ stdout JSON；无网络、无存储、无后台任务。

## 2. 关键路径时序

CLI 参数解析 → 运行检查 → 汇总 Report → 序列化 JSON → stdout → 退出码。

失败路径：未知 change → change-filter FAIL → JSON 失败行 → exit 1。

## 3. 数据所有权与一致性边界

无持久化数据；Report 是唯一内存状态源；JSON 是派生视图，不反向写状态。

## 4. 失败模式与降级

| 失败 | 检测 | 行为 | 用户可见 |
|------|------|------|----------|
| 未知 change | main 预检 | 不运行检查 | JSON 失败行 + exit 1 |
| 检查 FAIL | Report | 正常输出 JSON | fail 计数与 rows |
| 序列化异常 | Python 异常 | 进程失败 | 非零退出 + traceback |

## 5. 安全：信任边界、STRIDE、数据分级、PII/保留/驻留

N/A：无网络、无外部输入、无 PII；输出仅包含检查名、状态与已有诊断行。

## 6. 容量与性能预算

单次 CLI；输出大小与检查行数线性相关；不引入额外 IO。

## 7. 可观测性：日志/指标/追踪/关联 ID、SLI/SLO、告警、runbook

N/A：本地 CLI；退出码与 JSON 计数即观测面。

## 8. API/事件生命周期：版本、弃用、schema 演进

JSON 字段为 v1 形状，不承诺 schema 版本号；以后新增字段只追加，不删除既有键。

## 9. 迁移/回填/回滚

N/A：无数据迁移；回滚即移除 `--json` 分支。

## 10. 证据链接（spike、benchmark、CodeGraph）

| 证据类型 | 链接或命令 | 结论摘要 |
|----------|------------|----------|
| spike | N/A：单脚本改动 | 不需要 |
| benchmark | N/A：无性能目标 | 不需要 |
| CodeGraph | N/A：单文件改动 | 不需要 |
