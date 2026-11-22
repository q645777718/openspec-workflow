# 验收样本集: intent-adaptive-intake

**产出者**: Phase 1（`testing-acceptance-author`）  **消费方**: Phase 3 实现专家  
**同轮纪律**: 与 `design.md` 同轮非空。  
**说明**: 规程/校验器类 change；边界类目标运行时 **N/A（规程类）**。

| 判据 | 层 | VERIFY | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） | 清单行 |
|------|----|--------|--------------------------|------------------------------|--------|
| IA-R1-1 | L1 | `python3 scripts/verify.py intake --change intent-adaptive-intake`；`… intake --strict` | 合规 clarify → intake PASS（`G-IA-R1-1`） | 必答维 Missing 无处置 + `--strict` → FAIL（`B-IA-R1-1`） | INV-1..3 |
| IA-R2-1 | L1 | `python3 scripts/verify.py trace --change intent-adaptive-intake` | G2/G3 全覆盖 → PASS（`G-IA-R2-1`） | 删 REQ 行或留空 G2 列 + strict → FAIL（`B-IA-R2-1`） | INV-4..6 |
| IA-R3-1 | L2 | `python3 scripts/verify.py commands`；`python3 scripts/verify.py all --change intent-adaptive-intake` | 命令表含 intake/trace；all 执行两项（`G-IA-R3-1`） | 非 strict 缺口仅 ADVISORY 仍 PASS；缺注册则 commands/selftest 红（`B-IA-R3-1`） | INV-7..9 |
| IA-R4-1 | L1 | `python3 scripts/verify.py selftest`（A-T00 段） | 模板字段可解析；进度 1 条（`G-IA-R4-1`） | 字段不可解析 / 进度≠1 → selftest 红（`B-IA-R4-1`） | INV-10..11 |
| IA-R5-1 | L3 | `python3 scripts/verify.py selftest`；审阅 order-export | 好样本 intake/trace PASS；样例含画像与追溯（`G-IA-R5-1`） | 好样本缺形状 → selftest/审阅失败（`B-IA-R5-1`） | INV-12..13 |

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-PROFILE | IA-R1-1 | G-/B-IA-R1-1 |
| REQ-TRACE | IA-R2-1 | G-/B-IA-R2-1 |
| REQ-WIRE | IA-R3-1 | G-/B-IA-R3-1 |
| REQ-AT00 | IA-R4-1 | G-/B-IA-R4-1 |
| REQ-EXAMPLE | IA-R5-1 | G-/B-IA-R5-1 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| 画像缺字段 / 非法枚举 | IA-R1-1 | B 样本 |
| 必答维 Missing 无处置 | IA-R1-1 | strict |
| REQ 未入 trace | IA-R2-1 | |
| G2 缺设计/任务/AS | IA-R2-1 | |
| G3 缺测试/证据 | IA-R2-1 | |
| 孤儿 AS | IA-R2-1 | |
| 命令表缺 intake/trace | IA-R3-1 | |
| soft 误升 FAIL | IA-R3-1 | 非目标行为 |
| 模板字段不可解析 | IA-R4-1 | A-T00 |
| 样例/好样本缺形状 | IA-R5-1 | |

## seam × 边界类勾选

> 规程类 change：目标系统 10 类边界 **整表 N/A**。

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S-intake / S-trace / S-wire | N/A 规程 | N/A | N/A | 由 B-IA-* 覆盖非法枚举 | N/A | B-IA-* 种红 | N/A | N/A | N/A | N/A |

**理由**：无目标业务运行时输入域；极端场景由校验器夹具与双向样本承担。

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 可发现性 | L1 | `intake` | 合规 PASS | 缺画像 + strict FAIL |
| QAS-2 可追溯性 | L1 | `trace` | 全覆盖 | 缺行 FAIL |
| QAS-3 默认不误伤 | L2 | soft 夹具 | PASS+ADVISORY | 若 FAIL → 缺陷 |
| QAS-4 可升严 | L2 | `--strict` | 缺口 FAIL | — |
| QAS-5 量具 | L3 | `selftest` | 好全过 | 坏在预期处 |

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
| 种红 | 必答维 Missing 无处置后 `--strict`；或删 trace REQ 行 | intake/trace FAIL | IA-R1-1 / IA-R2-1 |
| 回滚 | 恢复文件 | 复绿 | 同上 |
| 证据 | 命令+输出入 evidence/ | 非口头 | 同上 |

## 样本缺口

- **本 change**：矩阵项均有 AS 行 ⇒ 缺口 = 0。
- **既有未改验证项**：不追溯；触发条件 = 其下次被修改。
