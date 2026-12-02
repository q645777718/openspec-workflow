# 验收样本集: cursor-sdd-e2e-dogfood

**产出者**: Phase 1（`testing-acceptance-author`）
**同轮纪律**: 本文件与 `design.md` 同轮非空。
**说明**: VERIFY 以仓库内脚本承担；禁止「人工对照」冒充。

| 判据 | 层（L1/L2/L3） | VERIFY（可执行命令，或 `N/A` + 理由） | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） | 清单行 ID |
|------|----------------|--------------------------------------|--------------------------|------------------------------|-----------|
| AS-E2E-1 | L1 | `python3 scripts/verify.py workpad --change cursor-sdd-e2e-dogfood` | 台账门禁行可核对 → PASS | 缺行/哈希不符 → FAIL | INV-1 |
| AS-E2E-2 | L1 | `python3 scripts/verify.py clarify --change cursor-sdd-e2e-dogfood` | 对齐产物形状合规 → PASS | 缺节 → FAIL | INV-1 |
| AS-H1-1 | L1 | `python3 scripts/decision_ctl.py status --change-dir openspec/changes/cursor-sdd-e2e-dogfood` | 存在 APPROVED 记录 → 可推进 | 全 PENDING → 阶段入口不得 PASS | INV-4 |
| AS-H1-2 | L1 | `python3 scripts/flow_gate.py phase --change-dir openspec/changes/cursor-sdd-e2e-dogfood --phase 1` | 决策与基线合法 → PASS | 缺批/无哈希 → FAIL 且含决策阻塞 | INV-4 |
| AS-H1-3 | L1 | `python3 scripts/req_ctl.py status --change-dir openspec/changes/cursor-sdd-e2e-dogfood` | 已确认基线 → OK | 哈希前进未再批 → 无 confirmed baseline | INV-9 |
| AS-HOST-1 | L1 | `python3 scripts/decision_ctl.py probe --host cursor` | level=H1 → 诚实 | 叙述弹窗但探测非弹窗 → 失败 | INV-5 |
| AS-REUSE-1 | L1 | 证据文件 `evidence/reuse-analysis.json` 存在且检索≥2 | REUSE 且有候选 → 入口可过 | 缺文件或检索<2 → codebase-aware FAIL | INV-3 |

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-1 | AS-E2E-1 / AS-E2E-2 | 通跑与对齐形状 |
| REQ-2 | 范围/质检（V2） | 不扩业务 |
| REQ-3 | V2 停住 | 洞→新 change |
| REQ-4 | AS-REUSE-1 | 复跑既有能力 |
| REQ-5 | AS-H1-1 / AS-H1-2 / AS-H1-3 / AS-HOST-1 | H1 与未批阻断 |

## Failure ↔ AS 映射

| 失败模式 | AS 判据 ID | 备注 |
|----------|------------|------|
| 未批推进 | AS-H1-2 | 阶段入口变红 |
| L3 无哈希 | AS-H1-1 | 拒绝答复 |
| 基线漂移 | AS-H1-3 | 需再批 |
| 证据空洞 | AS-E2E-1 | 台账/证据失败 |
| 宿主冒充 | AS-HOST-1 | 探测与叙述不一致 |

## seam × 边界类勾选

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| Seam-H1 | AS-H1-1 | AS-H1-2 | N/A：无越界面 | AS-H1-1 | AS-H1-1 | AS-H1-2 | N/A：无并发 | N/A：无业务会话 | AS-H1-3 | N/A：无调用量 |
| Seam-Gate | AS-H1-2 | AS-E2E-1 | V2-R2-1 | AS-H1-2 | AS-H1-1 | AS-H1-2 | N/A：WIP=1 | N/A：无业务会话 | AS-REUSE-1 | N/A：无调用量 |
| Seam-Evidence | AS-E2E-1 | AS-E2E-2 | V2-R2-1 | AS-E2E-1 | N/A：单台账 | AS-E2E-1 | N/A：无并发 | N/A：无业务会话 | AS-E2E-1 | N/A：无调用量 |

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 未批阻断 | L1 | 阶段入口脚本 | 已批 → PASS | 未批 → FAIL |
| QAS-2 证据可复跑 | L1 | 台账校验器 | 哈希可复算 → PASS | 缺哈希 → FAIL |
| QAS-3 宿主诚实 | L1 | 决策探测 | H1 → 通过 | 冒充弹窗 → 不通过 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 人类批准 → 阶段入口 PASS → 校验器 PASS → 证据落盘 |
| VERIFY | 阶段入口脚本 + 决策探测 |
| 完成层 | L1（控制面） |
| 禁止 | 跳过入口门禁、无输出宣称通过 |

## 闭环门闩（跨 seam / 跨进程 change 必填）

- N/A + 理由：无跨业务能力 hop；验证对象为流水线控制面本身。

## 可证伪固定样本

| 样本 | 种入 | 期望变红 | 回滚 |
|------|------|----------|------|
| B-H1-UNBOUND | 提交无哈希 L3 并尝试答复 | 拒绝答复 / 决策库自校验失败 | 取消该记录，带哈希重提 |
| B-GATE-PENDING | 决策全 PENDING 时跑阶段入口 | 阶段入口 FAIL 且需决策 | 真实 respond 后再跑 |
