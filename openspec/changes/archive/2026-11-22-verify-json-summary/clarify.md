# Clarify: verify-json-summary

**Change**: `verify-json-summary`
**Owner**: product-manager（本 change）
**状态**: dor-ready

## 0. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | CI 与自动化脚本消费 `verify.py` 结果，需要稳定 JSON | 用户 |
| 成功标准（可度量） | `--json` 输出可被 `json.load` 解析；pass/fail/skip 与人类输出一致；退出码不变 | 用户 |
| 非目标 | 不定义 schema 版本；不支持 `selftest --json`；不改门禁语义 | 用户 |
| 硬约束 | 只用 Python 标准库；不改变人类输出；不新增第三方依赖 | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | CI 脚本、发布流水线、开发者本地自动化 |
| 任务/旅程 | 运行检查 → 读取 JSON → 根据 fail 数决定是否阻断 |
| 数据与实体 | 检查行、状态、计数、change 过滤名 |
| 接口/集成 | CLI 参数 `--json`；stdout JSON；退出码 |
| 质量属性 | 可解析、计数一致、退出码兼容、无额外依赖 |
| 约束 | 单脚本；Python 3 标准库；人类输出不变 |
| 未知 | 未知 change 时 JSON 是否也要输出失败行（Q2） |

## 2. 覆盖网格

> 状态 ∈ {Clear, Partial, Missing}。

| # | 维度 | 检查点 | 状态 | 证据/处置 |
|---|------|--------|------|-----------|
| 1 | 功能范围与行为 | 只输出 JSON 还是追加到人类输出 | Clear | 决策 D1；只输出 JSON |
| 2 | 领域与数据模型 | 计数与 rows 的字段 | Clear | 决策 D3；rows 含 check/status/lines |
| 3 | 交互与 UX 流程 | 未知 change 的错误路径 | Partial | 问题 Q2；JSON 失败行 + exit 1 |
| 4 | 非功能质量属性 | 可解析性与计数一致 | Clear | 覆盖矩阵 T-JSON-01/02 |
| 5 | 集成与外部依赖 | 只用标准库 | Clear | 假设 A1；stdlib json |
| 6 | 边界与失败处理 | 未知 change、失败检查、人类输出兼容 | Missing | 问题 Q2（未知 change 的 JSON 输出） |
| 7 | 约束与权衡 | 不改 schema 版本、不改门禁 | Clear | 方向锚非目标 |
| 8 | 术语与一致性 | JSON 字段命名稳定 | Clear | 决策 D3；字段表 |
| 9 | 完成信号 | 命令可解析、计数一致、退出码不变 | Clear | DoR 与覆盖矩阵 |
| 10 | 占位符/模糊表述 | 无待补占位 | Clear | 全文检索无占位 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|
| Q1 | `--json` 只输出 JSON，还是追加到人类输出之后？ | 输出模式 | design / test | 5 | 2 | 10 | 只输出 JSON：机器可解析性最好 | 追加人类行：解析方需过滤前文 | 只输出 JSON | 用户 |
| Q2 | 未知 change 时是否也输出 JSON 失败行？ | 错误路径 | design / test | 4 | 2 | 8 | JSON 失败行：调用方统一解析 | 纯 stderr：JSON 调用方拿不到结构 | JSON 失败行 + exit 1 | 用户 |
| Q3 | rows 是否包含每行 lines？ | payload 结构 | design / test | 3 | 1 | 3 | 包含 lines：调试信息完整 | 只给计数：payload 更小但信息少 | 包含 lines | 假设 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | Python 3 标准库 `json` 足够，无新依赖 | 现有 verify.py 只用标准库 | 需要引入依赖，违反硬约束 | `python3 -m py_compile` + 运行 | backend | validated | 2026-12-01 |
| A2 | 现有退出码语义不变：有 FAIL 即 1 | CLI 合同与 CI 依赖 | CI 误判成功率 | 比较 `--json` 与人类输出退出码 | backend | validated | 2026-12-01 |
| A3 | rows 包含每行 lines 不会造成不可接受的大 payload | 检查行数量有限 | 输出过大或泄露内部信息 | 运行 `all --json` 检查体积 | backend | open | 2026-12-15 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 输出模式 | `--json` 只输出 JSON | 用户 Q1 | design / test | decided |
| D2 | 未知 change | JSON 失败行 + exit 1 | 用户 Q2 | design / test | decided |
| D3 | rows 结构 | 含 check/status/lines | 假设 A3 | design / test | decided |
| D4 | 退出码 | 与人类输出一致 | 用户 | test | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
