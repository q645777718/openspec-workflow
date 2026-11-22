# 验收样本集: architecture-fitness-gates

**产出者**: Phase 1（`testing-acceptance-author`；本轮由架构师代填，G2 独立复核）  
**消费方**: Phase 3 实现专家  
**同轮纪律**: 与 `design.md` 同轮非空。  
**说明**: 规程/校验器类 change；边界类目标运行时 **N/A（规程类）**。

| 判据 | 层 | VERIFY | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） | 清单行 |
|------|----|--------|--------------------------|------------------------------|--------|
| AF-R1-1 | L1 | `architecture` / `commands` / `selftest` / `rg`（独立；禁自指） | 合规 §1–§2 真实命令+evidence 指针 → PASS（`G-AF-R1-1`） | 人工对照 / print 占位 / 自指 + `--strict` → FAIL（`B-AF-R1-1`） | INV-1..3 |
| AF-R2-1 | L1 | `verify.py architecture` 与 `rg` 落盘 | Seam 行有真实命令+evidence/ 输出 → PASS（`G-AF-R2-1`） | 无输出 / seam-ok 玩具串 / print + strict → FAIL（`B-AF-R2-1`） | INV-4..6 |
| AF-R3-1 | L1 | `architecture-fitness` + `architecture` | 引用 ADR-0005/0006 含 Consequences/Revisit → PASS（`G-AF-R3-1`） | 缺 Revisit + strict → FAIL；难回退无 ADR + strict → FAIL（`B-AF-R3-1`） | INV-7..8 |
| AF-R4-1 | L2 | `python3 scripts/verify.py commands`；`all`；`selftest` | 命令表含 architecture-fitness；selftest 绿（`G-AF-R4-1`） | 未注册 ⇒ commands/selftest 红；soft 缺口仅 ADVISORY（`B-AF-R4-1`） | INV-9..11 |
| AF-R5-1 | L2 | 模板审阅 + selftest | 四节模板存在；design/review 纪律可核对（`G-AF-R5-1`） | 缺四节或审查轴无引用纪律 → 质检/selftest 不成立（`B-AF-R5-1`） | INV-12..13 |

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-FIT | AF-R1-1 | G-/B-AF-R1-1 |
| REQ-SEAM | AF-R2-1 | G-/B-AF-R2-1 |
| REQ-ADR | AF-R3-1 | G-/B-AF-R3-1 |
| REQ-WIRE | AF-R4-1 | G-/B-AF-R4-1 |
| REQ-TPL | AF-R5-1 | G-/B-AF-R5-1 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| 高优 QAS 人工对照 | AF-R1-1 | B 样本 |
| 缺命令/频率 | AF-R1-1 | |
| Seam 双无 | AF-R2-1 | |
| 非法整表 N/A | AF-R2-1 | D5 |
| ADR 缺 Consequences/Revisit | AF-R3-1 | |
| 难回退缺 ADR | AF-R3-1 | D4 |
| 命令表缺 architecture-fitness | AF-R4-1 | |
| soft 误升 FAIL | AF-R4-1 | 非目标行为 |
| 缺四节模板 / 审查轴无纪律 | AF-R5-1 | |

## seam × 边界类勾选

> 规程类 change：目标系统 10 类边界 **整表 N/A**。

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S-FitTpl / S-FitCli / S-SeamEv | N/A 规程 | N/A | N/A | B-AF-* 种红 | N/A | B-AF-* | N/A | N/A | N/A | N/A |

**理由**：无目标业务运行时输入域；极端场景由校验器夹具与双向样本承担。

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 可证伪 | L1 | `architecture-fitness` | 合规 PASS | 人工对照 + strict FAIL |
| QAS-2 Seam 有证 | L1 | 同上 | 兜底有输出 | 双无 FAIL |
| QAS-3 ADR 可再访 | L1 | 同上 | 节齐全 | 缺 Revisit FAIL |
| QAS-4 可发现 | L2 | `commands` | 差集空 | 未注册红 |
| QAS-5 不误伤 | L2 | soft 夹具 | PASS+ADVISORY | 若 FAIL → 缺陷 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | **N/A** — 以 selftest 为量具走通 |
| VERIFY | `python3 scripts/verify.py selftest` |
| 完成层 | L3 |
| 禁止 | 只改文档不跑 selftest |

## 闭环门闩（跨 seam / 跨进程 change 必填）

| 字段 | 值 |
|------|-----|
| 门闩 | **N/A** — 无跨 seam 业务主路径 |
| VERIFY | N/A |
| 禁止 | 用模块存在冒充业务闭环 |

### 闭环 hop 证据

- 整节 **N/A**：无 IX 业务 hop 需 CodeGraph；IX1–IX5 由 CLI 样本覆盖。

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | 高优 QAS 改为「人工对照」后 `--strict`；或删 Seam 证据；或去 ADR Revisit（夹具） | architecture-fitness FAIL | AF-R1-1 / AF-R2-1 / AF-R3-1 |
| 回滚 | 恢复文件 | 复绿 | 同上 |
| 证据 | 命令+输出入 evidence/ | 非口头 | 同上 |

## 样本缺口

- **本 change**：矩阵项均有 AS 行 ⇒ 缺口 = 0。
- **既有未改验证项**：不追溯；触发条件 = 其下次被修改。
