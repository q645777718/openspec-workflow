# Architecture: verify-summary-not-evaluated

**Change**: `verify-summary-not-evaluated`
**Owner**: engineering-software-architect
**范围权威**: clarify 方向锚 + selection-matrix（候选 A）

## 1. Context / Container（C4）

单进程命令行校验器。检查函数把结果写入内存 `Report`；汇总出口从同一 `Report` 读取分组结论。无数据库、无网络、无后台进程。

```text
[CLI] → [ALL_CHECKS 检查函数] → [Report.rows]
                                   ↓
                    [Report._segment / exit_code]
                       ↓                    ↓
              [print_summary]        [json_payload]
```

## 2. 关键路径时序

成功路径：`main` 逐项执行检查 → `Report.add` 累积行 → 汇总出口读取 `segments()` → 打印两段结论 → 返回 `exit_code()`。

失败路径：任一检查写入 FAIL → 分组状态 `fail` → 退出 1（即使另一组未评估）。

未评估路径：无活动 change → 业务检查写入 SKIP → 业务组 `evaluated=0` → 退出 2。

## 3. 数据所有权与一致性边界

- **状态权威**：检查结果只存在于单次运行的 `Report` 实例；不持久化、不跨进程共享。
- **一致性**：分组三态由 `_segment` 单点计算；文本与 JSON 不各自推导。
- **禁止**：在输出层重复实现三态判定；在检查函数里写分组结论。

## 4. 失败模式与降级

| 失败 | 检测 | 行为 | 用户可见 | 恢复 |
|------|------|------|----------|------|
| 组内存在 FAIL | `_segment` 先查 FAIL | 判 fail | 退出 1 | 修复失败检查 |
| 组内无适用检查 | `evaluated == 0` | 判 not_evaluated | 退出 2 | 提供活动 change 或显式接受未评估 |
| 文本与 JSON 分叉 | selftest JSON 对齐断言 | selftest 失败 | 退出非 0 | 统一走 `exit_code()` |
| 空闲态残留假 pass | selftest 空组夹具 | selftest 失败 | 退出非 0 | 检查补齐 SKIP 分支 |

## 5. 安全与信任边界

- 输入为本地仓库文件与命令行参数；无不受信网络输入。
- 不执行被检查内容中的代码（只做解析与聚合）。
- 无凭据、无 PII、无外部驻留。

## 6. 容量与性能预算

- 汇总复杂度 O(检查行数)；检查行数为常量级（约 40）。
- 不引入额外 I/O；selftest 运行时间与改动前同级。

## 7. 可观测性

- 人类输出：计数行 + 两段分组结论（pass / fail / NOT EVALUATED）。
- 机器输出：`overall` + `segments` + 计数 + 每行明细。
- 无指标/追踪需求（CLI 一次性运行）。

## 8. API/事件生命周期

- `--json` 只新增键（`overall` / `segments`），不改既有键语义。
- 退出码扩为 0/1/2；2 为新增语义，需文档与 CI 同步。

## 9. 迁移/回填/回滚

- **迁移**：无数据迁移；调用方需把退出 2 视为未放行。
- **回填**：不适用（无持久化）。
- **回滚**：还原 `Report` 汇总函数与空闲态分支；JSON 多余键可忽略。

## 10. 证据链接

| 证据类型 | 链接或命令 | 结论摘要 |
|----------|------------|----------|
| 量具自证 | `python3 scripts/verify.py selftest` | 新增分组三态断言 PASS |
| 干净态 | `python3 scripts/verify.py all` | 收口时执行：业务段 NOT EVALUATED，退出 2（证据落 `evidence/gates/clean-all.txt`） |
| 活动态 | `python3 scripts/verify.py all --change verify-summary-not-evaluated` | 收口时执行：两组 pass，退出 0（证据落 `evidence/verify-all.txt`） |
| 命令表 | `python3 scripts/verify.py commands` | 42/42 |
