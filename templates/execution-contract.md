# Execution Contract 模板（复制到 `openspec/changes/<name>/execution-contract.md` 后改写）

**Change**: `<name>`
**Status**: designed | awaiting-human | in-progress | …
**Owner**: （Phase 3 执行专家 slug，或文档票用 —）
**输入**: proposal.md、design.md、规约、acceptance-samples.md（**双输入**：无 AS 不得开实现票）
**范围权威**: Phase 0 对齐记录
**Blocked by（change 级）**: …
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief
**角色锁**：Phase 3 **禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行 / 并行约束：本流水线**不允许并行派发**；按 blocking edges 逐张推进。
- 垂直切片原则：每张票贯穿所需层，可独立 demo / verify。
- **W0 优先**：跨 seam / 新基础设施 / 跨进程契约 change，W0 走通骨架必须先于所有功能票；跨端契约 change 的 W0 宜为「契约 + 最薄可执行测」（L3）。
- **契约左移票序（跨 FE·BE / HTTP·MQ 契约 change 默认）**：`W0(契约+最薄测) → 契约/AS 就绪 → 实现票 → 联调回修（若红） → [可选]发布校验`；契约与 AS 未 human-ok 不得开实现票。
- **联调回修**：L2/L3 红须诊断摘要 + 迭代计数；默认 max 3，达上限 `blocked` 或 `ACCEPT_WITH_RISKS`。
- 禁止水平切片（先写所有表 / 所有接口 / 所有测试）。

## 1. W0 — Walking Skeleton / Viability Spike

- **Title**: 最薄端到端路径
- **What it delivers**: 入口 → 核心 → 存储/消息 → 出口的最小可运行链路；验证架构假设。
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: …
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `path/…`
- **AS refs**: （W0 对应 AS 行 id，逗号分隔；**必填**）
- **implementation notes**: 只实现最小字段与一条成功路径；不做功能扩展。
- **Acceptance criteria**:
  - [ ] AS「走通骨架」verify 全绿
  - [ ] 失败时回 Phase 1 修改架构决策
  - [ ] 证据（命令 + 输出）入台账

> 单模块、无跨 seam 的 change：可省略 W0，但必须在切片说明写“W0 N/A + 理由”。

## 2. T01 — `<capability-or-slice>`

- **Title**: …
- **What it delivers**: …
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `engineering-…` 或 —
- **attempt**: 0
- **DoD 层**: L1 | L2 | L3   ← 跨进程/MQ/UI 默认 L3；仅静态可 L1
- **落地文件集**:
  - `path/…`
- **AS refs**: `<PREFIX>-R…`, …（**必填**；无 AS refs 不得标 `in-progress`）
- **implementation notes**: （待 Phase 3）测试名宜 `AS-<id>` 可追溯
- **Acceptance criteria**:
  - [ ] `<PREFIX>-R…` …
  - [ ] 边界类适用行有 AS 双向样本可复造
  - [ ] 对应 QAS 的 fitness check 已执行（或 N/A + 理由）

#### 改前读路径（必填）

- **CodeGraph**：`<命令>` + 输出摘要（入口 / 调用者 / 状态写入点 / 相邻测试）；或 `N/A: <理由>`
- **复用实现**：`path:line` + 复用哪部分 + 必须改变哪部分；或 `N/A: <理由>`
- **静态图盲区**：Spring 装配 / 消息订阅 / DB 迁移等 → 配置或集成测试补证命令；或 `N/A: <理由>`

#### 改中走真实入口（必填）

- **失败用例（调用方）**：`<测试名>` + 红输出指针（证据路径或台账锚点）
- **实现后**：正常 1 次 + 失败 1 次（各写命令 + 输出指针）
- **改接口**：消费者编译 / 契约测试结果；或 `N/A: <未改接口>`
- **改状态**：持久化核对结果；或 `N/A: <未改状态>`

#### 改后验可用验可读（必填）

- **diff vs 预计影响面**：漏掉：…（可写「无」）／新增：…（可写「无」）
- **可读性维护任务**（独立评审者）：例「频率改为按设备型号配置」→ 能否指出「改哪里 / 哪些规则必须保留 / 跑哪个测试」
- **只能靠原作者讲解** ⇒ 登记命名 / 职责 / 耦合问题；否则写「可独立完成」

> 适用范围：实现票 `T01…`（**不含** W0 / 闭环门闩 / 测试一体化 / 联调 / 发布）。文档类 change 可在契约顶写整表 `> implement-trace N/A: <理由>`。机械核 = `verify.py implement-trace`（advisory；`--strict` 升 FAIL）。

## 3. T0N — …（按需增删）

（同上字段 + 三块；非实现票可省略三块）

## 4. 闭环门闩 ticket（跨 seam / 跨进程必填；可与末张票合并）

- **Title**: 主路径全链路签字 + 业务闭环 hop 取证
- **What it delivers**: 契约/AS 声明的闭环过线；`evidence/closed-loop.md` hop 表（WIRED/BROKEN）入台账
- **Blocked by**: 前置实现票
- **Status**: ready-for-agent
- **执行者**: `testing-integration`（闭环 hop 取证主责；实现者可草拟 hop，不得自判 WIRED 充 verified）
- **attempt**: 0
- **DoD 层**: L3（典型）
- **落地文件集**:
  - `openspec/changes/<name>/evidence/closed-loop.md`
- **Skills**: `business-closed-loop-check`（+ CodeGraph ensure/explore）
- **Acceptance criteria**:
  - [ ] AS「闭环门闩」verify 全绿
  - [ ] hop 证据表存在；结论 ∈ {WIRED, BROKEN, N/A}；主路径无未处理 BROKEN
  - [ ] `python3 scripts/verify.py closed-loop` PASS（或本票 N/A + 理由）
  - [ ] 可证伪证据（命令+输出）
  - [ ] Non-Goals 未误完成

> 无跨 seam：可省略本张独立票，但须在集成节写明「闭环 N/A」与理由。

## 5. 测试一体化票（实现票之后；可与末功能票后串行）

- **Title**: 测试一体化（L2/L3）
- **执行者**: `testing-integration`
- **DoD 层**: L2 或 L3
- **AS refs**: …
- **Acceptance criteria**:
  - [ ] 接口/边界用例已生成并执行（命令+输出）
  - [ ] UI 脚本：声明含 UI 则已跑或 `blocked`；否则 N/A+理由
  - [ ] 测试报告 + 缺陷清单入台账
  - [ ] **未**自填 `verified`
  - [ ] 故障推导：`test-strategy` §4′ 在信号触发（或高风险）时已齐；`verify.py fault-derivation` 绿（或适用 N/A+理由）
  - [ ] 反向验证：任一信号触发时 §4″ ≥1 行且结论为「抓住」（证据含命令+输出）；未触发可 N/A+理由

## 6. 联调回修（L2/L3 红时；可多轮，计入迭代）

- **Title**: 联调诊断回流
- **执行者**: `integration-diagnosis` → 回流 FE/BE
- **联调回修上限**: 3（可覆盖声明）
- **Acceptance criteria**:
  - [ ] workpad「联调迭代槽」已写诊断摘要 + 迭代号
  - [ ] 达上限则 `blocked` 或 `ACCEPT_WITH_RISKS`，禁止静默标绿

## 7. 发布校验票（仅声明发版时；否则整节 N/A）

- **Title**: 发布/冒烟校验
- **执行者**: `release-verification`
- **触发**: change/拆解/契约显式声明需要上线/发版
- **Acceptance criteria**:
  - [ ] 发布检查报告
  - [ ] 冒烟命令+输出（或工具不可用 → `blocked`）

## 8. 集成与验收

- [ ] W0 先于功能票完成（或 N/A + 理由）
- [ ] 闭环门闩入台账（或显式 N/A）
- [ ] Non-Goals 未误完成
- [ ] 边界类 R↔E 差集为空
- [ ] 每个高优先级 QAS 有 fitness check 或 N/A + 理由
- [ ] **Pass-state**：每张 done 票有命令+输出
- [ ] **Maker ≠ Checker**：未自填 verified
- [ ] **WIP=1**：至多一张 in-progress
- [ ] workpad 含**联调迭代槽**（表头：迭代 / 疑似端 / 诊断摘要 / 回流票 / 结果）

### Phase 4 习惯（注释）

同类 Standards/Spec/Architecture 问题累计可晋升为 lint/脚本/门禁；晋升可另开 change。
