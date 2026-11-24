# Assumptions: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Owner**: `product-manager`

> 假设台账。状态域：open | validated | invalidated | expired

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | Maven Central 可达且本地缓存足够（Spring Boot 3.3.5 / spring-kafka 3.2.4 / H2 2.2.224） | `curl` 返回 200；`~/.m2` 目录检查 | Java 构建不可完成，REQ-3/4 无法验证 | `mvn -B test` | backend | validated | 2026-12-01 |
| A2 | spring-kafka-test 3.2.4 嵌入式 broker 在 JDK 21 可用（需 surefire `--add-opens`） | 版本匹配 + 缓存存在 | 分布式用例需改为本地 KRaft 进程 | 集成测试首跑输出（`evidence/java/w0.txt`） | backend | validated | 2026-12-01 |
| A3 | 文件型 H2 可跨 Spring context 重启保留状态 | H2 2.2.224 支持 file URL | 重启用例只能声明为「容器重启」 | `evidence/java/restart-tests.txt` | backend | validated | 2026-12-01 |
| A4 | 当前会话模型可代表 intent Pre-Pass 执行者 | 用户决策 D2 | 通过率仅对该模型与提示词成立 | 报告注明模型与提示词哈希 | pm | open | 2026-12-31 |
| A5 | CodeGraph 1.6.2 可离线索引 Java 仓库 | CLI 1.6.2 且语言列表含 Java | 结构证据降级 blocked，需兜底命令 | `evidence/codegraph/status.txt`（20 files / 274 nodes） | architect | validated | 2026-12-01 |
| A6 | 归档 `prd-input.md` 的原始需求可独立理解且不含后续答案 | 归档文件检查 | 盲测输入需人工重写 | `evidence/intent/runner.txt`（泄漏 0 命中） | pm | validated | 2026-12-01 |
| A7 | 100k 参考实现基准在本机 P95 远低于 30s（不会因负载误判） | 纯内存 CSV 生成 | 基准可能 flaky | `evidence/perf/order-export-100k.json`（P95=0.187231s） | testing | validated | 2026-12-01 |
| A8 | 归档文档不可变（不重写历史）不影响活文档指导性 | 用户决策 D3 | 读者可能仍读归档旧值 | 归档勘误文件 | writer | validated | 2026-12-31 |
