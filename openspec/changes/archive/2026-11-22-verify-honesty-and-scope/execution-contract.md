# Execution Contract: verify-honesty-and-scope

**Change**: `verify-honesty-and-scope`  
**Status**: designed  
**Owner**: `engineering-backend-architect`  
**输入**: proposal.md、design.md、规约 `verify-honesty`、acceptance-samples.md（双输入）  
**范围权威**: Phase 0 对齐记录 + proposal Non-Goals  
**Blocked by（change 级）**: —  
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief  
**角色锁**：Phase 3 **禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行 WIP=1；按 blocking edges 逐张推进；**禁止**并行派发。
- **W0 N/A**：无跨 seam / 新基础设施运行时骨架（见 design §10）；量具走通由 T05 selftest 承担。
- 无 FE/BE 跨端契约票；无发布校验声明 ⇒ 发布校验整节 N/A。
- 垂直切片：规则声明 → 汇总/双结论 → 过滤 → G3 绑定 → selftest → 副本同步。

## 1. W0 — Walking Skeleton

**W0 N/A** — 理由：单仓规则集 + 校验器硬化；可行性由 T05 `selftest` 覆盖。

## 2. T01 — 规则/配置 G3 重钉 + 词汇表

- **Title**: WORKFLOW + config G3 artifacts/paths + glossary 机制术语
- **What it delivers**: 执行文档与配置清单中 G3 被审产物集与 R4 一致（含证据角色、排除台账）；词汇表补 G3 核验绑定 / change 作用域隔离（及双结论出口若缺）
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L1（静态声明）
- **落地文件集**:
  - `WORKFLOW.md`
  - `openspec/config.yaml`
  - `docs/glossary.md`
  - `CONTEXT.md`（可选：领域摘要与词汇表对齐，不复制机制定义）
- **AS refs**: `VH-R4-1`, `VH-X-1`
- **implementation notes**: 只改 G3 artifacts/paths 与文档表述；**禁止**改 G4/G5 paths（ATK-10）。per-ticket timeout 默认即可。
- **Acceptance criteria**:
  - [ ] G3 artifacts 语义 = 规约集 + 契约 + 实现产物集 + evidence 角色；不含整份 workpad
  - [ ] G3 `paths` 与 artifacts 可复算意图一致（含 `openspec/changes/{name}/evidence/**`；不含 `workpad.md` 作为绑定成员）
  - [ ] 词汇表含机制术语 + `_Avoid_`
  - [ ] Pass-state：检索/diff 证据入台账进度

## 3. T02 — 汇总三分计 + 双结论

- **Title**: verify.py 汇总三分计与双结论出口
- **What it delivers**: Report 汇总分列 PASS/FAIL/SKIP；SKIP 不计通过；同一次运行打印两段结论；任 FAIL ⇒ 非 0
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `scripts/verify.py`
  - `WORKFLOW.md`（命令表/门禁质量若需点名双结论）
- **AS refs**: `VH-R1-1`, `VH-R7-1`
- **implementation notes**: 测试名宜 `AS-VH-R1-1` / `AS-VH-R7-1`；修复既有「SKIP 计通过」公式。
- **Acceptance criteria**:
  - [ ] 汇总形状满足 G-VH-R1-1；B 样本能抓假绿
  - [ ] 双结论文案两段存在；任段 FAIL ⇒ 退出 ≠0
  - [ ] Pass-state：`python3 scripts/verify.py all` 命令+输出入台账

## 4. T03 — `--change` 过滤

- **Title**: `--change` 过滤接到所有 `change_dirs` 消费者
- **What it delivers**: CLI 支持 `--change <name>`；未传=全扫；传入则只查该活动 change 目录
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: `VH-R6-1`
- **implementation notes**: 枚举一切调用 `change_dirs`（及等价全扫）的检查函数并接过滤；未知名 ⇒ FAIL。ATK-5。
- **Acceptance criteria**:
  - [ ] `--change A` + 污染 B ⇒ A 相关检查不因 B 失败
  - [ ] 未传时 B 坏 ⇒ 总 FAIL
  - [ ] Pass-state：隔离命令+输出入台账

## 5. T04 — G3 gate_files 覆盖集

- **Title**: G3 复算覆盖 specs/contract/landing/evidence，排除 workpad
- **What it delivers**: `gate_files` / workpad 检查按新 paths 与契约落地并集复算；进度-only 不改哈希
- **Blocked by**: T01, T03
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `scripts/verify.py`
  - `openspec/config.yaml`（若 T01 未一次钉死则本票收口）
- **AS refs**: `VH-R4-1`, `VH-R5-1`, `VH-R3-1`
- **implementation notes**: 实现产物集仍来自契约落地声明；evidence 用 glob `openspec/changes/{name}/evidence/**`；缺必需证据相关检查 FAIL 非 SKIP。
- **Acceptance criteria**:
  - [ ] 复算成员与 R4 一致；台账不在绑定集
  - [ ] G-VH-R5-1 / B-VH-R5-1 哈希夹具通过
  - [ ] Pass-state：`python3 scripts/verify.py workpad` 命令+输出

## 6. T05 — selftest 夹具

- **Title**: selftest：隔离 + 哈希 + 汇总/双结论/缺证据
- **What it delivers**: selftest 与 all 共用清单；好全过；坏在预期检查失败；覆盖隔离、G3 哈希、三分计、缺证据
- **Blocked by**: T02, T03, T04
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L3
- **落地文件集**:
  - `scripts/verify.py`（selftest 段）
  - `openspec/changes/verify-honesty-and-scope/evidence/selftest.txt`
  - `openspec/changes/verify-honesty-and-scope/evidence/all.txt`
  - `openspec/changes/verify-honesty-and-scope/evidence/all-filtered.txt`
  - `openspec/changes/verify-honesty-and-scope/evidence/workpad.txt`
  - `openspec/changes/verify-honesty-and-scope/evidence/unknown-change.txt`
- **AS refs**: `VH-R2-1`, `VH-R1-1`, `VH-R3-1`, `VH-R5-1`, `VH-R6-1`, `VH-R7-1`
- **implementation notes**: 合并标准=好全过且坏在预期处失败；勿为绿而缩清单。
- **Acceptance criteria**:
  - [ ] `python3 scripts/verify.py selftest` 退出 0
  - [ ] 检查名集合与 all 差集为空
  - [ ] Pass-state：selftest 全输出入 evidence + 台账

## 7. T06 — 运行时副本同步

- **Title**: 运行时副本同步或 advisory 死文档声明
- **What it delivers**: 用户作用域两份运行时协议与规则集 revision 对齐；未授权则 advisory + 死文档风险入台账/归档遗留
- **Blocked by**: T01, T05
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - 用户作用域运行时协议副本（仅显式授权后；路径不入仓内哈希）
- **AS refs**: DoD「运行时副本」条；`VH-X-1`（间接）
- **implementation notes（续）**: 台账进度/死文档声明仍写 workpad，但 **workpad 不进落地文件集**（避免 G3/G4 基准与台账写入互相污染）。
- **implementation notes**: 规则集末次写入**之后**再同步；禁止伪造同步。
- **Acceptance criteria**:
  - [ ] 授权：副本 revision = 规则集当前 revision；两副本逐字节一致
  - [ ] 未授权：台账显式「死文档状态」+ 遗留风险；不判为实现缺陷假绿
  - [ ] Pass-state：`python3 scripts/verify.py revision` / `copies` 输出或 advisory 记录

## 8. 闭环门闩 / 测试一体化 / 发布校验

| 节 | 状态 |
|----|------|
| 闭环门闩 | **N/A** — 无跨 seam 业务主路径；IX 由校验器样本覆盖；无需 `business-closed-loop-check` hop 表 |
| 测试一体化票 | **合并进 T05**：本 change 质量主责为量具 selftest；不另派 L2/L3 业务 UI |
| 联调回修 | N/A — 无 FE/BE 联调 |
| 发布校验 | **N/A** — 未声明发版 |

## 9. 集成与验收

- [ ] W0 N/A 已声明
- [ ] 闭环 N/A 已声明
- [ ] Non-Goals 未误完成（尤其 G4/G5 paths）
- [ ] 边界类规程 N/A 已声明
- [ ] QAS-1..5 fitness check 已执行
- [ ] **Pass-state**：每张 done 票有命令+输出
- [ ] **Maker ≠ Checker**：未自填 `verified`
- [ ] **WIP=1**
- [ ] AS refs 齐全

### Blocking edges（串行）

```text
T01 → T02 → T03 → T04 → T05 → T06
         ↘________↗
```

（T04 显式 blocked by T01 与 T03；图示为串行主链。）

### Phase 4 习惯（注释）

同类量具假绿问题可晋升为更多 selftest 夹具；另开 change，不在本契约扩 G4/G5。
