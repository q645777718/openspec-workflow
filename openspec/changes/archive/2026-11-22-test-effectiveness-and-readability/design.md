# Design: test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`

## 0. 分步（S1–S5）

| 步 | 产出 |
|----|------|
| S1 | 问题与约束（advisory 量具、语言无关） |
| S2 | 机制：模板 + 校验器解析 + 接线 |
| S3 | 验证：selftest 正负样本 |
| S4 | 风险：假证据、死文档 |
| S5 | AS 与 design 同轮出口 |

## 1. 背景与目标

覆盖矩阵常停在「声明覆盖」。本 change 要求：passing 必须能追到已执行测试结果；质量度量由项目命令举证。

## 2. 质量属性 / QAS

| ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|----|------|------|------|------|---------------|
| QAS-1 | passing 行无 test-results 匹配 | strict FAIL | 检查结论 | test-evidence | `python3 scripts/verify.py test-evidence --strict --change test-effectiveness-and-readability` |
| QAS-2 | 缺 lint 度量行 | strict FAIL | 检查结论 | quality-metrics | `python3 scripts/verify.py quality-metrics --strict --change test-effectiveness-and-readability` |
| QAS-3 | passing 含（示例） | coverage FAIL | 检查结论 | coverage | `python3 scripts/verify.py coverage --change test-effectiveness-and-readability` |
| QAS-4 | 命令表缺子命令 | commands FAIL | 差集空 | commands | `python3 scripts/verify.py commands` |
| QAS-5 | selftest 负样本 | 抓住 | selftest 输出 | selftest | `python3 scripts/verify.py selftest` |

## 3. 业务落地映射

| 业务结果 | 机制 | 验收 |
|----------|------|------|
| 证明测过 | test-results + test-evidence | strict 下 passing 无匹配 FAIL |
| 证明可读性度量 | quality-metrics | 固定行齐全或 N/A |
| 裁判可见 | review 质量度量节 | 模板节存在 |

## 3′. 机制如何支撑 / 业务落地支撑

- **执行证据机制**：coverage 的 passing 状态不再自证；必须在 test-results 明细出现同测试 ID 且结果为 pass，由 `test-evidence` 机械核对。
- **质量度量机制**：固定五行由项目命令产出结果或合法 N/A；审查轴必须引用，避免「没跑度量却过审」。
- **假绿抑制**：占位「（示例）」在 passing 行直接令 coverage 失败；G3 态 P0 全 planned 在升严下失败。

## 4. Seams

| Seam | 说明 | 影响面证据 |
|------|------|------------|
| 校验器公共入口 | 新子命令 | architecture-fitness §3 / verify architecture |
| 模板公共形状 | evidence 新模板 | rg templates/evidence |

## 5. 候选方案与取舍

| 候选 | 决策因素 | 可逆性 | 结论 |
|------|----------|--------|------|
| A 内嵌 verify.py 子命令 | 与既有量具一致、stdlib、selftest 同源 | 高（可删子命令） | **采纳** |
| B 独立校验脚本 | 隔离但双入口漂移 | 中 | **否决**：分裂命令表与自证；改选触发=用户明确要求独立进程 |

否决理由：B 违反判据可达性（两套入口）。改选触发：用户单独立项要求独立 CLI。

## 5′. 选型


见 selection-matrix.md（两方案：内嵌 verify vs 外挂脚本 → 内嵌）

## 6. 结构影响面证据

见 architecture-fitness.md；命令为 verify.py architecture / commands / rg（非 print）。

## 7. 落地顺序

T00 模板 → T01 test-evidence → T02 quality-metrics → T03 接线 → T04 强化 coverage/refactor → T05 证据+selftest
