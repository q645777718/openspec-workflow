# Design · topology-fault-derivation

## 0. 设计会话分步（S1–S5）

| Step | 结论 |
|------|------|
| S1 范围 | 规则集 + 测试策略模板 + 校验器；不接 Temporal |
| S2 约束 | ADVISORY 默认；Phase 3 只增 fatal *形状* 第 6 项 |
| S3 结构 | 七信号与反向验证的表体只在测试策略；样本与契约只放指针 |
| S4 风险 | revision 漂移；selftest 假绿；断言 flaky 禁语；表头误判 |
| S5 出口 | AS 与 design 同轮；见 acceptance-samples |

## 候选方案与取舍

| 候选 | 做法 | 决策因素 | 可逆性 | 否决理由 / 改选触发 |
|------|------|----------|--------|----------------------|
| A | 最小扩展：在既有校验器增加 `fault-derivation` 子命令 | 复用既有 Report / 命令表 / selftest 基建；零新增依赖 | 可逆：删子命令即可回退 | 采纳。改选触发：子命令体积导致单文件不可维护，或需跨仓复用时 |
| B | 独立 `fault-lint` 包 | 概念隔离、可单独发版 | 部分可逆：需新增安装面与双入口 | 否决：新增依赖与双入口漂移风险高于收益；本 change 不引入外部包 |

决策因素：约束（仅标准库、单一权威落点）、可复跑、接线成本、安装面。否决理由与改选触发见上表。

## 质量属性 / QAS

| QAS ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|--------|------|------|------|------|---------------|
| QAS-FD-1 | CI 或门禁重复执行校验 | 同一输入得到同一 PASS/FAIL | 失败数为零且输出稳定 | 单文件校验器 + 固定形状规则 | `python3 scripts/verify.py fault-derivation --change topology-fault-derivation --strict` |
| QAS-FD-2 | 注入缺行 / flaky 断言 / 未抓住 | 校验器必须抓住 | 三个负样本全部 FAIL | selftest 变异夹具 | `python3 scripts/verify.py selftest` |

## 架构决策

1. 单表权威在测试策略文档。
2. 机械核训练规则：8 列、触发证据、L1/L2/L3、AS-id；反向验证结论必须为「抓住」。
3. 负样本：删 S1 / flaky 断言 / 结论改未抓住。
4. 表头按 Markdown 语义跳过，避免合法表头被当成数据行。

## 结构影响面

N/A — 无 seam、公共 API 或跨进程运行时变更。理由：本次交付规则集与校验器增量。

## W0 走通骨架

W0 N/A — 本 change 不交付可运行的多进程骨架；最小可运行验证由 selftest 三负样本承担（见 QAS-FD-2）。改选触发：若引入真实的跨进程故障注入运行时，须补 W0。

## 机制如何支撑业务落地

| 业务结果 | 机制 | 验收 |
|----------|------|------|
| 拓扑故障面显式推导 | 七信号表逐行 + 未触发理由 | FD-R1-1 / G-FD-R1-1 |
| 检测网可证伪 | 反向验证 + selftest 三负样本 | FD-R3-1 / G-FD-R3-1、B-FD-R3-1 |
| 默认不误伤、严格可挡 | ADVISORY 默认 + `--strict` | FD-R4-2 / G-FD-R4-2、B-FD-R4-2 |
| 运行时不落伍 | 命令表接线 + revision 同步 | FD-R4-1、FD-R4-3 / G-FD-R4-1、G-FD-R4-3 |
