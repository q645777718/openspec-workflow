# 验收样本集: implementation-depth-adjudication

| 样本 ID | 映射清单行 | 输入构造 | 预期 | 对应验证项 |
|---------|------------|----------|------|------------|
| G-IDA-R1-1 | E1 | 活动 change 含合格构成深度表 | verify constituent-depth PASS | IDA-R1-1 |
| B-IDA-R1-1 | E1 | 去掉表且不勾整表 N/A | FAIL | IDA-R1-1 |
| G-IDA-R2-1 | E2,E5 | 种子齐；一 shallow 含 upgrade: | PASS | IDA-R2-1 |
| B-IDA-R2-1 | E2,E5 | 删除 L4 种子行或 shallow 无 upgrade | FAIL | IDA-R2-1 |
| G-IDA-R3-1 | E4 | deep 行含 IDA-R\* 映射 | PASS | IDA-R3-1 |
| B-IDA-R3-1 | E4 | deep 映射列为空 | FAIL | IDA-R3-1 |
| G-IDA-R4-1 | E6 | 证据列为真实产物角色名/命令 | PASS | IDA-R4-1 |
| B-IDA-R4-1 | E6 | 证据列仅为 `TODO` | FAIL | IDA-R4-1 |
| G-IDA-R5-1 | E1 | WORKFLOW/AGENTS 含构成深度 fatal 关键词 | PASS | IDA-R5-1 |
| B-IDA-R5-1 | E1 | 删除该关键词（夹具） | FAIL | IDA-R5-1 |
| G-V2-R10-1 | E1 | gate-quality 增量与清单接线存在 | PASS | V2-R10-1 |
| B-V2-R10-1 | E1 | 夹具去掉接线句 | FAIL | V2-R10-1 |

### 边界类适用声明

| 边界类 | 适用？ | 理由 |
|--------|--------|------|
| 空与缺失 | 是 | 缺表、空映射 |
| 非法与畸形 | 是 | 非法深度值、纯占位证据 |
| 其余 8 类 | N/A | 无运行时并发/量级/耦合链路；规则形状能力 |

### 可证伪证据

见 `evidence/falsifiability-constituent-depth.md`（Phase 3 写入命令+输出）。
