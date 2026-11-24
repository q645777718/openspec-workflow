# Archive Report — verify-summary-not-evaluated

**归档时间**: 2026-11-24T12:50+0800
**结论**: archived

## 交付摘要

- 校验器汇总出口改为**分组三态**：`pass` / `fail` / `not_evaluated`。
- 空组或全 SKIP ⇒ `NOT EVALUATED`，`all` 退出 **2**；有活动 change 且全过 ⇒ 退出 0；任一 FAIL ⇒ 退出 1（优先于未评估）。
- 文本与 JSON 共用 `exit_code()`；JSON 新增 `overall` 与 `segments`（含计数与检查清单），既有键不变。
- 无活动 change 时业务段 0 个适用检查；只核仓库接线的混合检查以 `<name>-wiring` 归 OpenSpec 段，仓库级不变量始终执行。
- 量具自证新增 5 个案（空组 / PASS+SKIP / 业务 FAIL / 全 SKIP / 全空）与 JSON 对齐断言；定向变异关掉未评估分支会被抓住。
- 规则层四份文档同步；运行时副本 `revision` 更新为 `0f40d84ceb43`。

## 门禁与证据

| 门禁 | 结论 | baseline-hash | 说明 |
|------|------|---------------|------|
| G2 | pass（attempt 4） | `399f2cf5278f` | QC attempt 1 return → 2/3 pass → 4 复算（scoped 单检查） |
| G3 | pass（attempt 3） | `f581ad2903c6` | 证据刷新后重冻；含 4 行可复算门禁的 `verify-all` |
| G4 | pass（attempt 4） | `d26a672c03b1` | Review attempt 1/2 return → 3/4 pass（new-context） |
| G5 | pass（attempt 1） | `unrecomputable` | 归档目录与同步结果 |

- `evidence/verify-all.txt`：**PASS=39 FAIL=0 SKIP=0**（含 COMMAND 行），workpad 核到 **4 行可复算门禁**（G2/G3/G4）+ G5 不可复算。
- `evidence/gates/clean-all.txt`：干净态 **PASS=18 FAIL=0 SKIP=21**，业务段 `NOT EVALUATED`，**EXIT:2**。
- `evidence/gates/mutation.txt`：`MUTATION CAUGHT`（关掉未评估分支 ⇒ selftest 红）。
- `evidence/gates/revision.txt` / `copies.txt`：`revision=0f40d84ceb43`；两份副本逐字节一致。
- `evidence/gates/commands.txt`：42/42（未新增子命令）。

## 已知风险（非阻断，已记录）

| ID | 问题类别 | 落点 | 触发条件 |
|----|----------|------|----------|
| L-VS-EXIT | 单检查子命令在另一组为空时返回 2（检查本身可能 PASS） | `WORKFLOW.md` / 本归档 workpad | 调用方需按三态消费退出码时；fail-closed 可接受 |
| L-VS-WIRE | 空闲态只执行仓库级断言，change 级断言不执行 | `design.md` §架构决策 5 | 需要空闲态验证 change 级形状时（应先创建活动 change） |
| L-VS-CI | 本轮未改 CI 工作流文件（X9 显式范围外） | proposal §6 | 接入 CI 时须把退出 2 视为未放行 |
| L-VS-IDX | `verify-json-summary` 此前未登记 INDEX，已由本次补为 #24 | `openspec/specs/INDEX.md` | 下次索引审计时核对 #24 来源链 |
| L-VS-JSON-SCOPED | JSON 规约未显式写「单检查 overall 为 scoped 判定」 | `openspec/specs/verify-json-summary/spec.md` | 消费方对单检查 JSON 有歧义时（补 R2 说明） |
| L-VS-INV | `ALL_CHECKS ⊆ 两段并集` 未作为独立不变量断言 | `scripts/verify.py` | 下次改段集合时 |

## 归档动作

- `.openspec.yaml` status → `archived`。
- change 目录移动到 `openspec/changes/archive/2026-11-24-verify-summary-not-evaluated/`。
- 共享规约同步：`verify-honesty` 更新、`verify-json-summary` 更新（详见 `sync-report.md`）。
- 归档目录只读；后续修订须新 change 承接。
