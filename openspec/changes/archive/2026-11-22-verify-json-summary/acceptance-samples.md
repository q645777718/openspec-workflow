# 验收样本集：verify-json-summary

**产出者**: Phase 1（testing-acceptance-author）
**消费方**: Phase 3 实现（测试来源）

| 判据 | 层（L1/L2/L3） | VERIFY（可执行命令） | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） |
|------|----------------|----------------------|--------------------------|------------------------------|
| VJ-R1-1 | L1 | `python3 scripts/verify.py all --json` | 任意仓库 → JSON 可解析，pass/fail/skip 与人类输出计数一致 | 有活动 change → JSON 仍可解析，fail 数如实 |
| VJ-R1-2 | L1 | `python3 scripts/verify.py presence --json --change verify-json-summary` | 过滤名正确 → change_filter=verify-json-summary | 未知名 → JSON change-filter FAIL |
| VJ-R2-1 | L1 | `python3 scripts/verify.py all` | 人类输出含 PASS=/FAIL=/SKIP= 与两段结论 | 不带 --json 时行为不变 |
| VJ-R2-2 | L1 | `python3 scripts/verify.py all --json --change does-not-exist` | — | JSON 含失败行，退出码 1 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| 未知 change | VJ-R2-2 | JSON 失败行 + exit 1 |
| JSON 解析失败 | VJ-R1-1 | 视为实现缺陷 |
| 计数不一致 | VJ-R1-1 | 视为实现缺陷 |

## seam × 边界类勾选

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| CLI 输出 | N/A（无输入） | N/A | N/A | JSON 非法（负样本） | N/A | 未知 change | N/A | N/A | N/A | N/A |

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 可解析性 | L1 | `json.load` 解析 `all --json` | 合法 JSON | 无 |
| QAS-2 兼容性 | L1 | 人类输出对照 | 计数与结论一致 | 无 |
