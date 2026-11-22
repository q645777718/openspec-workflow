# 测试策略：intent-adaptive-intake

## 风险分层

| 风险 | 层 | 策略 |
|------|----|------|
| 画像/REQ 形状漏检 | L1 | `verify.py intake` + selftest 坏夹具 |
| 追溯缺行/孤儿 AS | L1–L2 | `verify.py trace` + 映射交叉 |
| 默认误伤旧 change | L2 | soft 非 strict ⇒ PASS+ADVISORY |
| 接线遗漏 | L2 | `verify.py commands` 差集 |
| 模板字段回归 | L1 | A-T00 selftest |
| 量具整体 | L3 | `verify.py selftest` |

## L1 / L2 / L3

- **L1**：单检查 CLI（intake/trace/commands）与模板字段解析
- **L2**：advisory vs strict、G2/G3 列约束、规则层声明一致性
- **L3**：selftest 端到端量具（好全过、坏在预期处、A-T00）

## 边界类

规程/量具类：目标业务运行时 10 类边界整表 N/A；负样本由 B-IA-* 与 selftest 种红承担。

## 可证伪

种红：删必答维处置 / 删 REQ 追溯行 / 去命令表行（仅夹具）→ 预期检查红；回滚复绿；命令+输出入 evidence。
