# 覆盖矩阵（trusted-evidence-and-reuse-precision）

| 需求 ID | 等价类 | 边界类 | 测试 ID | 层级 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| REQ-T1 | EC-1/EC-2 | 负：全字段伪造/跨项目/跨 change 借用 | T-SEARCH-NEG | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` | passing |
| REQ-T1 | EC-3/EC-4/EC-5 | 负：旧指纹/损坏存储/重复策略 | T-SEARCH-EDGE | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` | passing |
| REQ-T1 | EC-1 | 正：真实两策略/零候选/哈希复算 | T-SEARCH-POS | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` | passing |
| REQ-T2 | EC-6/EC-7 | 负：自声明归档/ADR/证据、伪造/过期登记 | T-LEGACY-NEG | L2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | passing |
| REQ-T2 | EC-6/EC-7 | 负：复制到其他 change/工作区、密钥不可用 | T-LEGACY-COPY | L2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | passing |
| REQ-T2 | EC-8/EC-12 | 正：登记子集关闭、范围外仍启用、普通 change 不受影响 | T-LEGACY-POS | L2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | passing |
| REQ-T3 | EC-9/EC-10 | 负：Java/Python/JS 声明、局部变量、导入、注释、字符串、测试名 | T-REUSE-NEG | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | passing |
| REQ-T3 | EC-9 | 负：声明+本地调用、仅类型定义 | T-REUSE-DECL | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | passing |
| REQ-T3 | EC-9 | 正：构造/实例调用/注入/继承/组合/静态调用 | T-REUSE-POS | L1 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | passing |
| REQ-T4 | EC-11 | 负：codebase-aware/reuse-first/控制器入口拒绝伪造 NEW | T-ENTRY-NEG | L2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests tests.test_workflow_runtime.ControllerTests.test_forged_reuse_analysis_rejects_before_commit` | passing |
| REQ-T4 | EC-11 | 正：入口接受真实记录与登记授权 | T-ENTRY-POS | L2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` | passing |
| REQ-T4 | — | 负：全量回归不掩盖环境限制（sandbox 未达 VERIFIED / 裸 ZIP 缺 git 历史均显式 skip） | T-REG | L3 | `python3 -m unittest discover -s tests -p 'test_*.py'`（545/539/0 errors/0 fail/6 skip；`CI=1` 同；裸 ZIP 11 skip） | passing |
