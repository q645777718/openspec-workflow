# Issue: 规格增量对齐上游：操作头增量层 + ship 归档自动合并（路线 b 方言共存）

## 需求来源

- 原话：「从你梳理出来的对照来看，一共需要改动多少个地方」→ 用户选定**路线 b（方言共存）**并指示「按照路线b进行」。
- 提出人 / 日期：amireux / 2026-12-21
- 上游参照：Fission-AI/OpenSpec（`schemas/spec-driven/templates/` 四模板 + `openspec archive` 合并语义）

## 现状（可核对）

- 相关文件：`scripts/osw_ship.py:1`（无 specs 合并逻辑）、`scripts/verify.py:1273`（`MATRIX_HEAD`/`DOD_HEAD` 只锚两节）、`templates/proposal.md`（无 Capabilities 节）、`templates/`（无 spec 增量模板）
- 现有行为：change 规约是整篇能力规约重写，无 ADDED/MODIFIED/REMOVED 操作头；`osw ship` 不把增量合并回 `openspec/specs/`，INDEX.md 靠 agent 手工登记；校验器无法机械判断一条 Requirement 是新增还是修改。
- 差距：与上游「归档即合并事实源 + 机器可读增量」语义存在实质偏差（此前对照已确认三处缺口中的两处，路线 b 不追 npm 分发）。

## 用户可感知变化

- 发布（`osw ship`）后主 spec 自动收到增量，INDEX.md 自动登记一行——不再手工同步。
- 新 change 的规约增量带操作头，机器可判断增/改/删。
- 纯重构/文档类变更可声明 `skip_specs`，免delta 强制。

## 复现方式

```bash
# 现状：ship 后主 spec 无变化（无合并步骤）
.venv/bin/python scripts/osw.py ship --change delta-parity   # MANIFEST 冻结即结束
```

## 影响面

- 涉及模块：`templates/`（+1 新模板、proposal 追加 1 节）、`scripts/verify.py`（check_specs 升级）、`scripts/osw_ship.py`（合并器）、`scripts/osw_new.py`（skip_specs 写入）、`tests/`（回归）
- 是否破坏兼容：**否**——主 spec 39 份保持本地 R + V-ID 方言不动（路线 b 核心承诺）；操作头只约束**增量层**新语法，旧 change 归档走人工路径不变。
- 是否需要迁移：否（存量 change 不追溯；新 change 起用操作头）。

## 明确不做（Non-Goals）

- 不把 39 份主 spec 迁移到上游内联语法（路线 a，已否决）。
- 不做 npm CLI / 多宿主 slash commands 分发（产品形态差异，非格式差异）。
- 不改变 S0–S6 状态机与 HITL 门禁语义。
