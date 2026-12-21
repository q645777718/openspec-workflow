# 阶段化规则包（core + phase）

**目标**：常驻上下文只保留状态机、角色边界、门禁原则与故障处理；各阶段只加载本阶段规则、模板与技能。
**不删门禁换体积**：核心不变量与每阶段门禁/出口必须仍在包内，体积下降由脚本核对。

机器可读定义 = [`openspec/ext/rule-packs.json`](../../openspec/ext/rule-packs.json)；
实现 = [`scripts/rules_pack.py`](../../scripts/rules_pack.py)。

## 1. 组成

- **core（常驻）**：四条铁律、门禁分级（含五门合取）、证据形态、**工具取证卫生**、判据可达性、阶段上下文清单、
  阶段进入协议、工具取证卫生操作节、门禁质量（preflight/清单）、词汇表状态机 / 门禁 / 工具取证术语。
- **phase 0–5（按需）**：本阶段执行节 + 相关规则节 + 模板 + 技能名 + 对应门禁。
  每阶段必须包含 `WORKFLOW.md` 的 `Phase N:` 节，否则 FAIL。
  Phase 0/3/4 额外加载扩展层文档（风险档位 / 任务图 / 机判边界），使子 Agent 实际拿到扩展规则。

`compose --phase N` 输出一份可直接喂给子 Agent 的解析后规则包，带逐节来源清单。

## 2. 完整性校验（`verify`）

1. 每个锚点在源文件中**唯一可解析**（标题前缀匹配；歧义/缺失 ⇒ FAIL）；
2. 每个源文件、模板、技能目录、专家文件、门禁 id 存在；
3. **同一节不得在多个包重复定义**：按文件行范围相交检测（含同一节被两个阶段各收一次）；
4. **核心不变量**全部落在 core；
5. 每阶段包含本阶段执行节与门禁；
6. 每阶段包 token 数 **严格小于**全量基线（`full_baseline` 三份文档串接）。

## 3. 上下文负担（实测）

测量口径：优先 `tiktoken:cl100k_base`；本机未安装 `tiktoken`，使用明确标注的近似法
`approx:cjk+ascii/4`（CJK 字符按 1 token，其余字符按 4 字符 ≈ 1 token）。
**近似值不是真实 tokenizer 结果**，报告中不得表述为精确 token 数。

| 包 | 行数 | 字符 | tokens（approx） | 相对全量 |
|----|------|------|------------------|----------|
| 全量基线（AGENTS + WORKFLOW + glossary） | 1888 | 88,391 | 45,814 | — |
| core + Phase 0 | 755 | 35,415 | 17,330 | −62.2% |
| core + Phase 1 | 734 | 33,011 | 16,493 | −64.0% |
| core + Phase 2 | 691 | 32,255 | 16,056 | −65.0% |
| core + Phase 3 | 755 | 31,266 | 15,821 | −65.5% |
| core + Phase 4 | 567 | 25,279 | 12,415 | −72.9% |
| core + Phase 5 | 592 | 26,301 | 13,022 | −71.6% |

`--profile slim`（`/sdd` 日常档，实际注入给 agent 的那份）：

| 包（slim） | 行数 | 字符 | tokens（approx） | 相对全量 |
|------------|------|------|------------------|----------|
| core + Phase 0 | 588 | 23,168 | 10,862 | −76.3% |
| core + Phase 1 | 787 | 27,307 | 12,693 | −72.3% |
| core + Phase 2 | 489 | 18,315 | 8,481 | −81.5% |
| core + Phase 3 | 520 | 17,337 | 7,638 | −83.3% |
| core + Phase 4 | 265 | 9,387 | 4,342 | −90.5% |
| core + Phase 5 | 292 | 9,530 | 4,366 | −90.5% |

机器可读证据：[`docs/testing/rule-pack-burden.json`](../testing/rule-pack-burden.json)（full）、
[`docs/testing/rule-pack-burden-slim.json`](../testing/rule-pack-burden-slim.json)（slim）。

**复现**（数字过期就重跑这两条，不要手改）：

```bash
python3 scripts/rules_pack.py measure --out docs/testing/rule-pack-burden.json
python3 scripts/rules_pack.py measure --profile slim --out docs/testing/rule-pack-burden-slim.json
```

## 4. 使用

```bash
# 实际入口：flow_gate 在每阶段加载 core+phase，并写 .flow/load-phase-N.json
python3 scripts/flow_gate.py phase --change-dir openspec/changes/<name> --phase 3

python3 scripts/rules_pack.py verify                 # 完整性 + 体积下降
python3 scripts/rules_pack.py compose --phase 3      # 打印 Phase 3 规则包
python3 scripts/rules_pack.py compose --phase 3 --out /tmp/pack3.md
python3 scripts/rules_pack.py measure --json --out docs/testing/rule-pack-burden.json
```

目标项目接法：把 `compose --out` 的结果作为子 Agent 的系统/任务上下文；不要手改解析结果。
规则变更后重新 `measure`，并把新数据写回报告。

## 5. 边界与限制

- **语义性禁读**（"实现者中间推理不得进入评审"）不做机判；由 `templates/context-manifest.yaml`
  与 Phase 2/4 独立审查承担。脚本只在 `verify` 输出中标注该边界。
- 标题锚点对**措辞**敏感：改标题等于改规则包契约，必须同步改 `rule-packs.json` 并重跑 `verify`。
- 体积下降只对 `full_baseline` 成立；若把更多文档加入基线，比例会变化，必须重测而不是复用旧数。
- 本机没有真实 tokenizer ⇒ 报告中的 token 列只能作为**相对负担**，不能用于计费估算。
