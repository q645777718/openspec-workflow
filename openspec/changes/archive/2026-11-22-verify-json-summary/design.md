# 设计说明：verify-json-summary

## 1. Architecture Overview

单脚本 CLI：`argparse` → 检查函数 → `Report` → 人类输出或 JSON 输出。无新进程、无网络、无持久化。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|----------------|
| QAS-1 可解析性 | CI 调用 `all --json` | 输出合法 JSON | `json.load` 成功 | `Report.json_payload` + `json.dumps` | `python3 -c 'json.load(...)'` |
| QAS-2 兼容性 | 现有用户不带 `--json` | 人类输出不变 | 计数与结论一致 | 仅在 `args.json` 分支走 JSON | 命令：`python3 scripts/verify.py all` 对照 |
| QAS-3 失败可诊断 | 未知 change | JSON 失败行 + exit 1 | `change-filter` FAIL | 复用既有 FAIL 分支 | 断言：`test $? -eq 1` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A 在 `print_summary` 后追加 JSON | 改动最小 | 复用现有输出 | 机器解析需过滤前文 | 高 | 否决 | — |
| B `Report.json_payload` + `--json` 分支 | 机器可解析优先 | 输出干净、字段稳定 | 新增少量分支 | 高 | 采纳 | schema 版本化需求出现时 |
| C 独立子命令 | 关注点分离 | 不影响现有 CLI | 命令表与入口增多 | 中 | 否决 | 单检查 JSON 需求扩大时 |

## 3′. 机制如何支撑（业务落地支撑）

主路径 N/A：本 change 是 CLI 工具内部增强，无面向用户业务结果。

## 4. Seams

- CLI 参数边界：`--json` 只影响输出分支。
- `Report` 边界：新增只读序列化方法，不改检查逻辑。
- 退出码边界：保持既有 `failed()` 语义。

## 5. 决策记录

采用候选 B；ADR 见 `docs/adr/0006-verify-json-summary.md`。

## 6. 失败模式

| 失败 | 检测 | 行为 |
|------|------|------|
| 未知 change | main 预检 | JSON 失败行 + exit 1 |
| 检查 FAIL | Report | JSON 含 fail 行 |
| 序列化异常 | Python 异常 | 非零退出 + traceback |

## 7. API / Contract

CLI 选项：`--json`；JSON 字段：`pass/fail/skip/rows/change_filter`；`rows[]` 含 `check/status/lines`。

## 8. Data Model

无持久化数据；`Report.rows` 是内存源，JSON 是派生视图。

## 9. Migrations

N/A：无数据迁移；移除 `--json` 分支即回滚。

## 10. Walking Skeleton

W0：`all --json` 最小路径（解析成功、计数一致），DoD 层 L3（端到端 CLI）。

## 11. Evolution

后续如需 schema 版本，可新增 `schema_version` 字段；不删除既有键。

## 12. 落地顺序

先 `Report.json_payload`，再 CLI 分支，最后 README 与测试证据。

## 13. 自查

- [x] 字段稳定
- [x] 人类输出不变
- [x] 未知 change 有失败行
- [x] 无新依赖

## 14. 逻辑流

`args.json` → 运行检查 → `json_payload` → stdout → 退出码。
