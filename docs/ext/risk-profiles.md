# 流程风险档位（light / standard / high）

**目标**：让日常小改动不再按大变更的文档深度执行，同时**不削弱**安全、正确性与测试门禁。
取值与清单的唯一机器可读落点 = [`openspec/ext/risk-profiles.json`](../../openspec/ext/risk-profiles.json)；
模板 = [`templates/risk-profile.md`](../../templates/risk-profile.md)。

## 1. 三档定义

| 档位 | 适用 | 不变量 |
|------|------|--------|
| `light` 轻量 | 小范围、低风险：无硬信号、软信号未达阈值、影响面可证有限 | 仍须 G0→G2→G3→G4→G5；仍须需求确认、正/负样本、已执行测试、审查与台账 |
| `standard` 标准 | 常规功能：至少 2 个软信号，或无法证明影响面有限 | 完整产物集（架构 / 选型 / 适应度 / 测试策略） |
| `high` 高风险 | 任一硬信号命中，或证据未知 | 标准 + 专项证据（安全 / 迁移 / 兼容 / 并发 / 回滚 / 隐私）+ 故障推导证据 |

**轻量不是"跳过门禁"**：它只是允许 `constituent-depth` / `test-strategy` / `selection-matrix` /
`architecture*` 等并列文档以**带理由的 N/A** 收口（`na_allowed_artifacts`），
而 `clarify` / `design` / `spec` / `acceptance-samples` / `equivalence-inventory` /
`acceptance-attack-list` / `contract` / `requirement-trace` / `qc-report` / `review-report` /
`workpad` / `evidence/test-results` / `evidence/coverage-matrix` **一律不得 N/A**。

## 2. 判定规则（不是按行数）

### 2.1 信号表

| 类型 | signal-id |
|------|-----------|
| 硬（任一命中 ⇒ high） | `authz` `security` `data-migration` `irreversible` `pii` `payment` `public-api-compat` `concurrency-distributed` |
| 软（计数 ≥ 2 ⇒ standard） | `infra-runtime` `cross-module` `user-facing` `observability` `test-infra` |
| 负向（只用于说明范围小） | `docs-only` `typo-only` `isolated-util` |

判定顺序：

1. 任一硬信号 `是` ⇒ `high`；
2. 任一信号 `未知`，或 `是` 但证据为空/占位 ⇒ 视为未知 ⇒ `high`（"有风险但证据不足 ⇒ 升级评估"）；
3. 软信号命中数 ≥ `soft_threshold`（默认 2）⇒ `standard`；
4. 其余 ⇒ `light`。

**声明档位不得低于计算档位**。声明更保守（更高）允许，但必须在 `升级理由` 写明原因。
文档里手写的 `计算档位` / `一致` 必须与脚本复算一致，否则 FAIL（禁止手写"通过"）。

### 2.2 轻量的硬护栏

- **影响面证据**：`§1 变更概览` 六项必须填写；`受影响能力数 ≤ 1`、`受影响模块数 ≤ 2`，
  `对外接口 / 数据结构迁移 / 权限安全 / 并发顺序` 四项必须为"否"；缺失或超限 ⇒ 声 `light` FAIL；
- 硬信号命中 ⇒ 声 `light` 直接 FAIL；
- 命中但证据占位 ⇒ 完成态 FAIL（plan 阶段可先升 high 继续）；
- `evidence/test-results.md` 必须有已执行测试记录（`exit=0` / `Tests run: … Failures: 0` / `OK`），N/A 不算；
- `acceptance-samples.md` 必须同时含 `positive` 与 `negative` 样本；
- 完成态（done）必需门禁 = G0/G2/G3/G4；归档态（archived）才额外要求 G5；
  必需门禁行必须 `结论=pass`、`verified=true`、`baseline-hash` 为 12 位十六进制。

## 3. 正反例（3 组 + 边界）

| # | 场景 | 期望 | 原因 |
|---|------|------|------|
| 1 | 纯文案修正，只改一个 README 段落；无鉴权/数据/接口/并发 | `light` PASS | 负向信号，软信号 0 |
| 2 | 小工具函数 + 已有等价测试；不跨模块 | `light` PASS | 负向 + 0 软信号；测试证据仍必须存在 |
| 3 | 给导出接口加"按部门筛选"参数，接口已对外开放 | `high` | `public-api-compat` 硬信号；还需权限边界分析 |
| 4 | 新增登录权限判断 / 数据回填 | `high`（声 light/standard 均 FAIL） | `authz` / `data-migration` 硬信号 |
| 5 | 跨两个模块 + 用户可见交互，但不碰权限/数据 | `standard` | 2 个软信号达阈值 |
| 6 | 说不清是否改权限、证据写 `—` | `high`（声 light FAIL） | 证据未知 ⇒ 升级评估 |

反例纪律：**不允许**用"改动小 / 行数少 / 用户说轻量"替代信号表；脚本只认信号与证据。

可持久复跑的示例（`classify` 会复算档位，单测会断言声明=计算）：

- [`examples/light-docs-typo.md`](examples/light-docs-typo.md) → `light`
- [`examples/standard-cross-module.md`](examples/standard-cross-module.md) → `standard`
- [`examples/high-api-permission.md`](examples/high-api-permission.md) → `high`

## 4. 使用

```bash
# 实际入口（/sdd 必须调用）：start 会判档位 + 加载 core/phase-0 规则包并写 .flow/route.json
python3 scripts/flow_gate.py start --change-dir openspec/changes/<name> --phase 0

# 只判档位（独立排查用）
python3 scripts/risk_profile.py check --change-dir openspec/changes/<name> --stage plan

# G2/G3/G4：产物、门禁、测试证据全核对（G0–G4）
python3 scripts/risk_profile.py check --change-dir openspec/changes/<name> --stage done

# 归档后：额外要求 G5（G5 不能当完成前置）
python3 scripts/risk_profile.py check --change-dir openspec/changes/<name> --stage archived

# 只复算一个 profile
python3 scripts/risk_profile.py classify --profile openspec/changes/<name>/risk-profile.md

# 量具自证（10 个正反例）
python3 scripts/risk_profile.py selftest
```

## 5. 校验边界（机判 vs 人判）

**机判**：档位一致性、硬信号拦截、必需产物存在/N/A 合法性、门禁行形状、测试执行标记、样本正负词。

**人判**：信号证据是否真实充分、影响面判断是否符合业务、轻量是否被滥用。
脚本不能证明"这个改动真的低风险"；它只能证明"声明与证据、产物、门禁一致"。
