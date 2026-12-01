# Selection Matrix: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**Owner**: `engineering-software-architect`
**决策对象**: 采用「现有模块内签名存储/登记」还是「独立证据服务/仅加强字段」

## 0. 选型顺序（四步闸）

| 步 | 动作 | 退出条件 | 本次证据（命令 / 路径 / 链接） | 缺口与去向 |
|----|------|----------|--------------------------------|------------|
| ① | 明确决定因素：不重复建设、可逆、可回归、安全 fail closed | 硬约束可判定不合格 | 用户指令 §二 全局约束 | 无 |
| ② | 查本地实现：`scripts/wf/code_assets.py`、`scripts/wf/capabilities.py` 已承载复用/能力 | 本地基线判定完成 | `rg -n "record_search|verify_applied|capabilities" scripts/`（见 `evidence/structure-impact.txt`） | 无 |
| ③ | 有缺口再外查 | 未触发：本仓已有实现且可闭合 | 未触发：理由=现有模块已覆盖 | 无 |
| ④ | 最小实验定案：先做签名记录回读与登记校验 | 假设已验证 | `tests/test_trusted_evidence_and_legacy.py` | 改选条件=现有模块无法承载跨机共享/密钥托管 |

## 1. 评价标准

| 标准 | 来源（QAS/约束） | 权重 | 硬/软 | 说明 |
|------|------------------|------|-------|------|
| 不重复建设 | 用户指令 §二 | 5 | 硬 | 新建重复服务直接不合格 |
| 安全 fail closed | QAS-1/2/3 | 5 | 硬 | 无法证明即拒绝 |
| 可逆性 | design §3 | 4 | 软 | 高可逆优 |
| 可回归 | QAS-1..4 | 5 | 软 | 有定向测试 |
| 历史兼容 | 用户指令 §二.6 | 4 | 软 | 保留 legacy 机制 |

## 2. 候选

| 候选 | 做法 | 优点 | 失败模式 | 运维成本 | 迁移成本 | 可逆性 |
|------|------|------|----------|----------|----------|--------|
| A 沿用现状 | 只加强字段/正则 | 零迁移 | 无法阻止整段伪造，缺陷仍在 | 低 | 低 | 可逆 |
| B 最小扩展 | 现有模块内签名记录/登记 + 引用证据 | 闭合且不重复建设 | 需显式迁移旧分析 | 低 | 低 | 可逆 |
| C 独立证据服务 | 新服务接管证据/授权 | 概念统一 | 重复实现、新增基础设施 | 高 | 高 | 部分 |

## 3. 加权评分

| 标准 | 权重 | A | B | C |
|------|------|---|---|---|
| 不重复建设 | 5 | 5 | 5 | 1 |
| 安全 fail closed | 5 | 1 | 5 | 4 |
| 可逆性 | 4 | 5 | 5 | 3 |
| 可回归 | 5 | 2 | 5 | 4 |
| 历史兼容 | 4 | 4 | 5 | 3 |
| **加权分** | — | 76 | 115 | 69 |

## 4. 敏感性

- 「安全 fail closed」权重降至 3 时 B 仍最高；结果不敏感。
- 若出现跨机共享证据或密钥托管硬需求，B 的运维成本上升，需重开选型。

## 5. Kill criteria

- 违反「无法证明即拒绝」硬约束 ⇒ 淘汰（A）。
- 违反「不重复建设」硬约束 ⇒ 淘汰（C）。

## 6. Spike（目标/方法/结果/结论）

- **目标**: 证明执行层签名记录能让真实查询通过、全字段伪造被拒
- **方法**: 临时项目 + `record_search` 两条 + 手工伪造两条，分别跑 `verify_applied(NEW)`
- **结果**: `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` → 56 tests OK（见 `evidence/test-results.md`）
- **结论**: 推进 B（最小扩展）

## 7. ADR（链接/决策/Consequences/Revisit Triggers）

- **链接**: `adr-0001-trusted-evidence-and-legacy-authorization.md`
- **决策**: 选 B（现有模块内最小扩展）
- **Consequences**: 需迁移旧 NEW 分析；需维护登记密钥
- **Revisit Triggers**: 跨机证据共享、密钥托管、正式语言解析器需求
