# 验收样本集: tool-evidence-hygiene

**产出者**: Phase 1（`testing-acceptance-author`）  **消费方**: Phase 3 实现专家（测试来源）
**同轮纪律**: 本文件与 `design.md` 同轮非空。
**说明**: 本 change 为纯规则文档，VERIFY 以仓库内校验器命令承担；禁止用「人工对照」冒充。

| 判据 | 层（L1/L2/L3） | VERIFY（可执行命令，或 `N/A` + 理由） | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） |
|------|----------------|--------------------------------------|--------------------------|------------------------------|
| AS-TEH-1 | L1 | `python3 scripts/rules_pack.py verify` | 三节齐备 → PASS | 删除任一节 → FAIL |
| AS-TEH-2 | L1 | `python3 scripts/rules_pack.py verify`（重复定义节检测） | 三节各归其位 → PASS | 同一节出现在两包 → FAIL |
| AS-TEH-3 | L1 | `python3 scripts/rules_pack.py verify` | core 含三锚点 → PASS | 删除一个锚点 → FAIL |
| AS-TEH-4 | L1 | `python3 scripts/verify.py revision` + `copies` | 标记=复算值且两份 sha256 一致 → PASS | 篡改标记/两份不一致 → FAIL |
| AS-TEH-5 | L1 | `git diff` 核对 + `python3 scripts/verify.py commands` | 门禁清单与分级表未新增条目；命令表 42 行 → PASS | 新增 gate-id 或改分级 → 审查判违规 |
| AS-TEH-6 | L1 | `N/A` — 为行为纪律，无可执行断言；由 Phase 4 审查文档文本核对 | 操作节含「至多短重试一次」→ 通过 | 出现「连环重试」→ 审查判违规 |

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-1 | AS-TEH-1 / AS-TEH-2 / AS-TEH-3 | 三落点 + 职责切分 + core 挂载 |
| REQ-1 | AS-TEH-4 | 运行时副本生效 |
| REQ-1 | AS-TEH-5 / AS-TEH-6 | 不新增门禁 + Aborted 纪律 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| 锚点缺失 / 标题漂移 | AS-TEH-1 / AS-TEH-3 | 规则包校验失败 |
| 副本未同步或篡改 | AS-TEH-4 | revision/copies 失败 |
| 新增假门禁 | AS-TEH-5 | commands 核对失败 |

## seam × 边界类勾选

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S1 规则构建器 | AS-TEH-1 | AS-TEH-3 | AS-TEH-5 | AS-TEH-1 | AS-TEH-2 | AS-TEH-1 | N/A：无并发 | N/A：无会话 | AS-TEH-2 | N/A：无调用量 |
| S2 派生副本 | AS-TEH-4 | AS-TEH-4 | N/A：无越界面 | AS-TEH-4 | AS-TEH-4 | AS-TEH-4 | N/A：无并发 | N/A：无会话 | AS-TEH-4 | N/A：无调用量 |

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 锚点稳定 | L1 | `python3 scripts/rules_pack.py verify` | 三锚点可解析 → PASS | 改名锚点 → FAIL |
| QAS-2 副本同步 | L1 | `python3 scripts/verify.py revision` | 标记=复算 → PASS | 标记落后 → FAIL |
| QAS-3 包体量 | L1 | `python3 scripts/rules_pack.py measure --json` | 各 phase reduction_pct 记录 | 某 phase 超全量 → 校验失败 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 锚点声明 → 规则构建器 → 阶段包输出 |
| VERIFY | `python3 scripts/rules_pack.py verify` |
| 完成层 | L1（规则装配层） |
| 禁止 | 只改文档不验锚点解析、只跑安装不验 revision |

## 闭环门闩（跨 seam / 跨进程 change 必填）

- N/A + 理由：非跨 seam change，无业务闭环 hop。

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | 临时从 core 锚点数组删除工具取证卫生条目 | `rules_pack.py verify` 变红（锚点缺失） | AS-TEH-3 |
| 回滚 | 恢复锚点 | 校验复绿 | AS-TEH-3 |
| 证据 | 命令 + 输出入 workpad | 非口头 | AS-TEH-3 |

## 样本缺口

- **本 change**：REQ-1 的判据均有 AS 行，缺口 = 0。

## 双向样本（positive / negative）

- positive：三锚点齐备、revision 与复算值一致 → 规则包与修订校验 PASS。
- negative：删除任一锚点或篡改副本标记 → 对应校验 FAIL（可证伪）。
