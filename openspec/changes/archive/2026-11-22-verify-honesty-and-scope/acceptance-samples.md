# 验收样本集: verify-honesty-and-scope

**产出者**: Phase 1（`testing-acceptance-author`）  **消费方**: Phase 3 实现专家  
**同轮纪律**: 与 `design.md` 同轮非空。  
**说明**: 规程/校验器类 change；边界类目标运行时 **N/A（规程类）**。层列：L1=CLI/输出契约，L2=绑定与隔离规则，L3=端到端量具自证。

| 判据 | 层 | VERIFY | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） | 清单行 |
|------|----|--------|--------------------------|------------------------------|--------|
| VH-R1-1 | L1 | `python3 scripts/verify.py all`；`python3 scripts/verify.py selftest` | 混合含 SKIP、无 FAIL → 汇总分列；SKIP 不计通过；退出 0（`G-VH-R1-1`） | 注入 ≥1 FAIL → 退出 ≠0；或伪造「SKIP 计通过」公式 → 自证失败（`B-VH-R1-1`） | INV-1..4 |
| VH-R2-1 | L3 | `python3 scripts/verify.py selftest` | 好样本全 PASS；all∩selftest 名集差集空（`G-VH-R2-1`） | 坏样本未在预期检查 FAIL / 清单差集非空 → selftest 失败（`B-VH-R2-1`） | INV-5..7 |
| VH-R3-1 | L2 | selftest 缺证据夹具；或手动移除活动 change 必需证据后跑相关检查 | 证据齐全 → 对应检查可 PASS（`G-VH-R3-1`） | 缺必需证据 → 该检查 FAIL 非 SKIP；业务门禁结论否（`B-VH-R3-1`） | INV-8..9 |
| VH-R4-1 | L2 | `python3 scripts/verify.py workpad` + 配置声明核对 | 声明与复算成员 = 规约+契约+落地+证据；不含台账（`G-VH-R4-1`） | 配置仍仅台账或漏证据 → FAIL（`B-VH-R4-1`） | INV-10..11 |
| VH-R5-1 | L2 | 夹具：复制 change 树，仅改 workpad 进度后再复算 | 仅进度/Confusions → 哈希不变（`G-VH-R5-1`） | 改 evidence 或 spec → 哈希应变；若不变 → FAIL（`B-VH-R5-1`） | INV-12..13 |
| VH-R6-1 | L2 | `python3 scripts/verify.py <check> --change A`（实现后）+ selftest 隔离夹具 | `--change A` + B 污染 → A 相关仍 PASS（`G-VH-R6-1`）；未传时 B 坏 ⇒ 总 FAIL | 过滤未接到消费者 → 隔离夹具红（`B-VH-R6-1`） | INV-14..16 |
| VH-R7-1 | L1 | `python3 scripts/verify.py all` 输出断言 | 两段结论文案存在；全无 FAIL → 退出 0（`G-VH-R7-1`） | 缺一段或任段 FAIL 仍退出 0 → FAIL（`B-VH-R7-1`） | INV-17..19 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| 汇总假绿（SKIP 计通过） | VH-R1-1 | B 样本 |
| 量具漏检 | VH-R2-1 | 坏样本未抓 |
| 缺证据 SKIP 冒充 | VH-R3-1 | |
| G3 成员声明漂移 | VH-R4-1 | |
| 进度误触 / 证据不触哈希 | VH-R5-1 | |
| 作用域泄漏 | VH-R6-1 | |
| 双结论缺段或退出码错 | VH-R7-1 | |
| 未知 change 名 | VH-R6-1 | 期望 FAIL（实现票细化） |

## seam × 边界类勾选

> 规程类 change：目标系统 10 类边界 **整表 N/A**。

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S-summary / S-filter / S-g3-bind / S-dual | N/A 规程 | N/A | N/A | N/A | N/A | 由 B-VH-* 种红覆盖 | N/A | N/A | N/A | N/A |

**理由**：无目标业务运行时输入域；极端场景由校验器夹具与双向样本承担（与 `test-quality` 规程类出口一致）。

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 诚实汇总 | L1 | `verify.py all` / selftest | INV-1..2 → 计数诚实 | INV-3..4 → 非 0 / 禁假绿 |
| QAS-2 量具自证 | L3 | `verify.py selftest` | 好全过 | 坏在预期处失败 |
| QAS-3 G3 绑定 | L2 | `verify.py workpad` + 夹具 | 进度不变哈希 | 证据改变哈希 |
| QAS-4 隔离 | L2 | `--change` 夹具 | A 不受 B 污染 | 漏过滤 → 红 |
| QAS-5 双结论 | L1 | `verify.py all` | 两段+退出 0 | 缺段或 FAIL→非0 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | **N/A** — 无跨 seam 运行时骨架；以 selftest 为量具走通 |
| VERIFY | `python3 scripts/verify.py selftest` |
| 完成层 | L3（量具） |
| 禁止 | 只改文档不跑 selftest |

## 闭环门闩（跨 seam / 跨进程 change 必填）

| 字段 | 值 |
|------|-----|
| 门闩 | **N/A** — 本 change 无跨 seam 业务主路径（规则集+校验器） |
| VERIFY | N/A |
| 禁止 | 用模块存在冒充业务闭环 |

### 闭环 hop 证据

- 整节 **N/A**：无 IX 业务 hop 需 CodeGraph 取证；跨能力 IX1–IX5 由校验器行为样本覆盖。

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | selftest 坏夹具 / 临时把 SKIP 计入通过 / 配置仅台账 / 去掉 `--change` 过滤 | 对应检查或 selftest 红 | VH-R1-1 … VH-R7-1 |
| 回滚 | 恢复实现与配置 | 复绿 | 同上 |
| 证据 | 命令+输出写入 `openspec/changes/verify-honesty-and-scope/evidence/` | 非口头 | 同上 |

## 样本缺口

- 本 change 新增 VH-R1–R7 验证项均有成对 G/B。
- INV-20（G4/G5）：显式推迟；**触发条件** = 下次改该门禁覆盖集的 change。
- 既有未改验证项不追溯；触发 = 其下次被修改。
