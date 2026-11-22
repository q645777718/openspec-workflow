# 测试策略：architecture-fitness-gates

## 风险分层

| 风险 | 层 | 策略 |
|------|----|------|
| 高优 QAS 人工对照漏检 | L1 | `architecture-fitness` + B 样本「人工检查」 |
| Seam 双无漏检 | L1 | Seam 无证据负样本；strict FAIL |
| ADR 缺 Revisit 漏检 | L1 | 缺节负样本 |
| 默认误伤旧 change | L2 | soft 非 strict ⇒ PASS+ADVISORY |
| 接线遗漏 | L2 | `verify.py commands` 差集 |
| 量具整体 | L3 | `verify.py selftest` 正负夹具 |

## L1 / L2 / L3

- **L1**：单检查 CLI（architecture-fitness / architecture / commands）与表字段解析
- **L2**：advisory vs strict、整表 N/A 规则、规则层声明一致性
- **L3**：selftest 端到端（好全过、坏在预期处）

## 边界类

规程/量具类：目标业务运行时 10 类边界整表 N/A；负样本由 B-AF-* 与 selftest 种红承担。

## 可证伪

种红：高优 QAS 改为「人工对照」/ 删 Seam 证据行 / 去掉 ADR Revisit 节（夹具）→ 预期检查红；回滚复绿；命令+输出入 evidence。
