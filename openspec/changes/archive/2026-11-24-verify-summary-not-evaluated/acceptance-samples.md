# 验收样本集 · verify-summary-not-evaluated

## 等价类

| EQ | 描述 | 样本（VM ID） |
|----|------|---------------|
| EQ-TRI | 分组三态判定 | VH-R1-1 |
| EQ-NEV | 空组与全 SKIP | VH-R8-1 |
| EQ-EXIT | 退出码与优先序 | VH-R1-1 / VH-R7-1 |
| EQ-JSON | 文本与 JSON 对齐 | VJ-R1-1 / VJ-R2-1 |
| EQ-SELF | 量具自证 | VH-R2-1 |
| EQ-DOC | 文档同步 | VH-X-1 |
| EQ-COPY | 副本 revision | VH-R4-1 |
| EQ-GUARD | 既有判定不变 | VH-R2-1 |

## 双向样本（按 VM ID 成对）

| VM ID | 类型 | ID | 步骤 | 期望 | 证据命令 |
|-------|------|----|------|------|----------|
| VH-R1-1 | G- | G-VH-R1-1 | revision PASS + workpad PASS | 两组 pass；退出 0 | `python3 scripts/verify.py selftest` |
| VH-R1-1 | B- | B-VH-R1-1 | revision PASS + workpad FAIL | 业务段 fail；退出 1 | `python3 scripts/verify.py selftest` |
| VH-R2-1 | G- | G-VH-R2-1 | 未变异 selftest | 退出 0 | `python3 scripts/verify.py selftest` |
| VH-R2-1 | B- | B-VH-R2-1 | 关掉未评估分支 | selftest 红 | `python3 scripts/mutation-verify-summary.py` |
| VH-R3-1 | G- | G-VH-R3-1 | 活动 change 证据齐 | 对应检查 PASS | `python3 scripts/verify.py coverage --change verify-summary-not-evaluated` |
| VH-R3-1 | B- | B-VH-R3-1 | 移除证据文件 | 对应检查 FAIL（非 SKIP） | selftest 缺证据夹具 |
| VH-R4-1 | G- | G-VH-R4-1 | G3 声明与复算一致 | workpad PASS | `python3 scripts/verify.py workpad --change verify-summary-not-evaluated` |
| VH-R4-1 | B- | B-VH-R4-1 | 通过后改 evidence | workpad 报 drift | selftest G3 哈希夹具 |
| VH-R5-1 | G- | G-VH-R5-1 | 仅改进度条目 | 哈希不变 | selftest G3 进度无关夹具 |
| VH-R5-1 | B- | B-VH-R5-1 | 改证据文件 | 哈希变化 | selftest G3 证据漂移夹具 |
| VH-R6-1 | G- | G-VH-R6-1 | 指定本 change | 不因其它 change 失败 | selftest 隔离夹具 |
| VH-R6-1 | B- | B-VH-R6-1 | 未指定且其它 change 坏 | 总跑失败 | selftest 隔离夹具 |
| VH-R7-1 | G- | G-VH-R7-1 | 两组全过 | 两段标签均为 pass | `python3 scripts/verify.py selftest` |
| VH-R7-1 | B- | B-VH-R7-1 | 业务段 FAIL | 标签 fail + 失败清单 | `python3 scripts/verify.py selftest` |
| VH-R8-1 | G- | G-VH-R8-1 | 干净态 `all` | 业务段 NOT EVALUATED；退出 2 | `python3 scripts/verify.py all` |
| VH-R8-1 | B- | B-VH-R8-1 | 空组被当 pass | 断言失败 | `python3 scripts/mutation-verify-summary.py` |
| VJ-R1-1 | G- | G-VJ-R1-1 | `all --json` | overall/segments 字段齐 | `python3 scripts/verify.py all --json` |
| VJ-R1-1 | B- | B-VJ-R1-1 | 删 segments 字段 | JSON 断言失败 | selftest JSON 对齐断言 |
| VJ-R1-2 | G- | G-VJ-R1-2 | `--json --change` | change_filter 正确 | `python3 scripts/verify.py all --json --change verify-summary-not-evaluated` |
| VJ-R1-2 | B- | B-VJ-R1-2 | 未知名 | change-filter FAIL | `python3 scripts/verify.py all --json --change no-such-change` |
| VJ-R2-1 | G- | G-VJ-R2-1 | 文本与 JSON 同输入 | 返回码一致（0/1/2） | `python3 scripts/verify.py all --json` |
| VJ-R2-1 | B- | B-VJ-R2-1 | 两出口分叉 | 对齐断言失败 | selftest JSON 对齐断言 |
| VJ-R2-2 | G- | G-VJ-R2-2 | 未知 change | JSON 失败行；退出 1 | `python3 scripts/verify.py all --json --change no-such-change` |
| VJ-R2-2 | B- | B-VJ-R2-2 | 未知 change 被当 0 | 断言失败 | 同上 |

## 边界类

| 边界 | 覆盖 |
|------|------|
| 空与缺失 | 空 Report（两组皆未评估） |
| 边界值 | 恰好 1 个非 SKIP + 其余 SKIP ⇒ pass |
| 越界与超限 | N/A：无容量边界 |
| 非法与畸形 | 未知状态值不在本轮范围（per-check 判定不变） |
| 重复与乱序 | FAIL 与未评估并存 ⇒ FAIL 优先 |
| 失败注入 | 变异关掉未评估分支 |
| 并发与幂等 | N/A：单进程纯内存 |
| 清洁上下文 | N/A：无会话态 |
| 耦合链路 | N/A：无外部依赖 |
| 量级阶梯 | N/A：无性能阶梯；触发条件 = 引入大规模行聚合时 |

## 可证伪证据

- `evidence/gates/clean-all.txt`：干净态业务段 NOT EVALUATED，退出 2。
- `evidence/gates/mutation.txt`：MUTATION CAUGHT。

## AS 索引

| AS-id | 陈述 |
|-------|------|
| AS-TRI-01 | 分组三态判定 |
| AS-NEV-01 | 空组/全 SKIP 未评估 |
| AS-EXIT-01 | 退出码与 FAIL 优先 |
| AS-JSON-01 | JSON 与文本同语义 |
| AS-SELF-01 | 量具自证新增断言 |
| AS-DOC-01 | 四份文档同步 |
| AS-COPY-01 | 副本 revision 同步 |
| AS-GUARD-01 | 既有判定与命令表不变 |

## 指针

表体权威 = `test-strategy.md` 的 §4′/§4″/§4‴；本文件只承载样本 ID 与期望。
