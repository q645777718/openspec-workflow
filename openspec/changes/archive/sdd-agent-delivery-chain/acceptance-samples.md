# 验收样本集: sdd-agent-delivery-chain

**产出者**: Phase 1（testing-acceptance-author 协同）  
**消费方**: Phase 3  
**纪律**: 与 design 同轮；规则集变更样本。

| 判据 | 层 | verify | 正常路径 | 边界/异常路径 |
|------|----|--------|----------|----------------|
| ADC-R1-1 | L1 | 检查器：拆解文档首行 `# 需求拆解` + 前10行 `**需求源模式**`（见 evidence） | PASS | 改标题/删模式行 → FAIL |
| ADC-R2-1 | L1 | 检索 design 模板「条件强制」契约/DDL 与 N/A 理由 | 命中 | 删句 → 失败 |
| ADC-R3-1 | L1 | 检索 AGENTS 清单 FE/BE「提交主责」 | 两者均命中 | 删前端主责 → 失败 |
| ADC-R4-1 | L1 | 读 `testing-integration` 边界：L2/L3 + 禁止 verified | 命中 | 删禁止句 → 失败 |
| ADC-R5-1 | L1 | 检索「联调诊断」与「现实检验」分流 + 迭代上限 | 命中 | 删分流 → 失败 |
| ADC-R6-1 | L1 | 检索发布校验「声明触发」与 N/A | 命中 | 无 N/A 规则 → 失败 |
| ADC-R7-1 | L1 | 三专家文件存在；清单计数=专家 md 数 | 一致 | 删一文件或错计数 → 失败 |
| ADC-R8-1 | L2 | `python3 scripts/verify.py` 交付链相关项 | 好样本 PASS | 种红缺槽 FAIL 且含 FIX |
| ADC-R9-1 | L1 | 检查器：`### R9` 节含三词 + 矩阵行 `ADC-R9-1`（见 evidence） | PASS | 节内三词被替换 → FAIL |
| ADC-R8-2 | L3 | 三处副本检索约定探测句（如 `testing-integration`） | 权威源+Cursor+ZCode 均命中 | 仅权威源 → L3 失败 |

## Failure↔AS

| 失败模式 | AS |
|----------|-----|
| 无拆解仍进 Phase1 | ADC-R1-1 异常 |
| 跨端无契约 | ADC-R2-1 异常 |
| 测试一体化自填 verified | ADC-R4-1 异常 |
| 专家文件缺失 | ADC-R7-1 异常 |
| verify 无交付链检查 | ADC-R8-1 异常 |
| 副本未同步 | ADC-R8-2 异常 |

## seam × 边界类

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 |
|------|----------|--------|------------|------------|------------|----------|------------|
| S-roster | ADC-R7-1 | N/A — 无数值阈值 | N/A — 无配额 | N/A — 无解析器 | N/A — 清单唯一权威非消息序 | ADC-R4-1 | N/A — 文档串行变更 |
| S-artifact | ADC-R1-1 | N/A — 文档模板 | N/A — 无限流断言 | ADC-R2-1（缺理由 N/A） | N/A — 无事件序 | ADC-R9-1 | N/A — 单写者 |
| S-verify | ADC-R8-1 | N/A — 布尔检查 | N/A — 无容量 | N/A — 无二进制协议 | N/A — 检查集固定序 | ADC-R8-1 种红 | N/A — 校验器单进程 |
| S-sync | ADC-R8-2 | N/A — 存在性 | N/A — 无上限断言 | N/A — 文本同步 | N/A — 全量覆盖 | ADC-R8-2 故意不同步 | N/A — 同步脚本串行 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 新专家边界骨架 → experts → 同步 → 三处命中探测句 |
| verify | experts PASS + 三处 `rg testing-integration` |
| 完成层 | L3 |
| 禁止 | 只改权威源宣称同步完成 |

## 闭环门闩

| 字段 | 值 |
|------|-----|
| 门闩 | 交付链 R1–R9 权威源绿 + 三处副本探测句 + revision 更新 |
| verify | ADC-R8-1 + ADC-R8-2 + DoD 清单 |
| 禁止 | 仅改 README；Non-Goals 误完成（引入 runtime） |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红 | 暂时移除一新专家文件或改错清单计数 | ADC-R7-1 失败 | ADC-R7-1 |
| 回滚 | 恢复 | 复绿 | ADC-R7-1 |
| 种红 | 破坏交付链 verify 所断言的槽位/声明 | ADC-R8-1 FAIL | ADC-R8-1 |
| 回滚 | 恢复 | 复绿 | ADC-R8-1 |
| 种红 | Cursor 副本去掉探测句 | ADC-R8-2 失败 | ADC-R8-2 |
| 回滚 | 重新同步 | 复绿 | ADC-R8-2 |
| 证据 | 命令+输出入 evidence/ | 非口头 | falsifiability*.md |
