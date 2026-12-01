# Architecture Fitness: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。
**分级**: 默认 advisory；`verify.py architecture-fitness --strict` 升 FAIL。

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | NEW 不得只凭分析 JSON 字段通过 | design D1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` | 每次改动 |
| C2 | 强制能力不得由 change 自声明关闭 | design D2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | 每次改动 |
| C3 | 声明/弱引用不得算复用 | design D3 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | 每次改动 |
| C4 | 三个真实入口共用校验 | design D4 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` | 每次改动 |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 不可伪造 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` | 每次改动；断言：伪造/篡改/跨域全拒绝 | `evidence/test-results.md` |
| QAS-2 授权可审计 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | 每次改动；断言：自声明/伪造/复制全拒绝 | `evidence/test-results.md` |
| QAS-3 语义精确 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | 每次改动；断言：声明样本拒绝、真实引用通过 | `evidence/test-results.md` |
| QAS-4 入口一致 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` | 每次改动；断言：入口拒绝伪造/自声明 | `evidence/test-results.md` |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 查询证据 | 是 | 兜底：`rg -n "verify_search_evidence" scripts/` 与 `rg -n "record_search" scripts/` | PASS=14 调用点；evidence/structure-impact.txt | — |
| S2 能力授权 | 是 | 兜底：`rg -n "capabilities" scripts/flow_gate.py` | PASS=4 能力解析点；evidence/structure-impact.txt | — |
| S3 引用证据 | 是 | 兜底：`rg -n "verify_applied" scripts/` | PASS=2 调用点；evidence/structure-impact.txt | — |

- CodeGraph 生命周期：本轮已可用（1.6.4，lifecycle fingerprint 197d6d182398）；兜底 `rg` 输出仍保留在 `evidence/structure-impact.txt`，便于无 CodeGraph 环境复跑。

## 4. ADR 一致性

| ADR | 一致性 | 说明 |
|-----|--------|------|
| ADR-0004（术语分层） | 一致 | 未新增机制术语；拒绝原因使用既有术语 |
| ADR-0005（动态派发） | 一致 | 未改派发语义 |
| ADR-0007（决策编排） | 一致 | 未改决策门禁，只改能力解析来源 |

- 结论：本 change 不引入新的架构决策；三项选择为局部实现决策（design §5），不触发 ADR。
