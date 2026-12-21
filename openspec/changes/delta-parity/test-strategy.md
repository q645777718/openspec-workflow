# Test Strategy: delta-parity

## 1. 范围

控制面：规格增量的上游对齐语法（ADDED/MODIFIED/REMOVED 操作头）、`osw ship` 归档自动合并、校验器增量分支、skip_specs 豁免。

## 2. 层次

| 层 | 内容 | 命令 |
|----|------|------|
| L1 单元 | 合并器翻译规则（落号/替换/删除/幂等/拒绝） | `python3 -m pytest -q tests/test_delta_merge.py -k DeltaMergeTests` |
| L2 校验器 | 操作头识别 / D2 等价规则 / skip_specs / N1 错拼头 | `python3 -m pytest -q tests/test_delta_merge.py -k DeltaVerifyTests` |
| L3 全量回归 | 存量 39 份主 spec 不迁移（路线 b 承诺）+ 全套行为 | `python3 -m pytest -q tests/` |
| L4 校验器自证 | verify all（specs / test-evidence / presence 等 44 项） | `python3 scripts/verify.py all` |

## 3. 可证伪（对应 plan.md 反向用例）

- 错拼头 `## Added Requirements` 被静默放过 → 失败（N1）
- 合并半成品落盘（无 tmp + os.replace）→ 失败（N2）
- 存量主 spec 被改写 → 失败（N3，路线 b 承诺）
- ADDED 无 V-ID 行仍合并 → 失败（合并后 R↔V 覆盖变红）
- MODIFIED/REMOVED 目标缺失仍发布 → 失败（fail closed，D8）

## 非功能测试范围

| 类别 | 适用 | 状态 | 方法 / 证据 |
|---|---|---|---|
| 回归（存量用例） | 是 | 已执行 | `python3 -m pytest -q tests/`（832 passed, 5 skipped，含 20 条本 change 新增用例全绿） |
| 性能 | 否 | N/A | 本变更为文档格式解析与一次性归档合并，无热路径；单文件合并为线性扫描 |
| 并发 | 否 | N/A | 合并仅发生在 `osw ship`（单命令单进程）；tmp + os.replace 原子写 |
| 安全/权限 | 否 | N/A | 不涉及鉴权、网络或仓库外路径；合并目标限定 `openspec/specs/` |
| 可观测性 | 否 | N/A | 合并统计经 ship 输出与 INDEX.md「结果」列可见，无新增指标契约 |
