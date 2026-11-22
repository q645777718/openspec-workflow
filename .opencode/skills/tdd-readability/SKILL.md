---
name: tdd-readability
description: >-
  Phase 3 TDD 可读性 companion：与上游 tdd 并联必读。重申 Red→Green→Refactor，
  约束构造注入与测试夹具膨胀（Factory / Builder / Object Mother），挂钩 codebase-design。
  适用于 /opsx-apply、TDD 实现、构造参数过多、测试 arrange 难读。非 pinned 斜杠。
---

# TDD Readability（本仓自建 companion）

> **门禁权威在规则层**（`AGENTS.md` / `WORKFLOW.md`）。本技能重申并给出可抄作业细则。  
> **不改**上游 `.opencode/skills/tdd/` 任何字节；上游「Refactoring is not part of the loop」被规则层**有意覆盖**。

## 何时加载

凡 Phase 3 走 `tdd` + `implement` 的实现 ticket：**开场必读**本文件（与 `tdd` 并联）。  
preflight 须确认本技能目录存在。

## RGR（必须完整）

1. **Red** — 先写失败测试（行为 / seam）。  
2. **Green** — 最短代码让测试过。  
3. **Refactor** — **必做**：测试保持绿时收口设计（合并参数、命名工厂、加深模块、清测试 arrange）。  
4. 台账写入 `### Refactor 收口`：`done(<最短自述>)` 或 `N/A(<理由>)`，禁止空自述。  
5. 跑 `python3 scripts/verify.py refactor-log`（形状）。

深模块词汇查阅 `/codebase-design`（reference，非另开设计阶段）。

## 构造注入（advisory 软预算）

**只注入**跨进程边界或非确定性依赖（IO、时钟、随机、第三方客户端）。  
纯值对象、小 helper、同模块协作对象：**直接构造**或命名工厂，不要为「可测」把一切塞进构造函数。

| 信号 | 动作（advisory） |
|------|------------------|
| 生产构造参数 **≥ 8** | 台账 Confusions/进度记一条「为何未拆 / 参数对象计划」；优先拆模块或参数对象 |
| 测试 arrange 对同一领域对象 **≥ 3** 次裸构造 | 抽 Factory / Builder / Object Mother |

**本表不单独挡 G3。**

## 测试数据：Factory → Builder → Mother

**优先命名工厂（带默认值）**：

```text
User.forTest(role: admin)   // 或 createTestUser({ role: 'admin' })
```

**工厂参数变多（约 ≥3 个常改字段）再上 Builder**：

```text
aUser().withRole('admin').unverified().build()
```

**稳定场景用 Object Mother**：

```text
TestUsers.admin() / TestUsers.expiredSession()
```

### 反例（禁止当常态）

```text
new Order(
  new OrderId(...),
  new CustomerId(...),
  new Money(...),
  new Address(...),
  new ShippingPolicy(...),
  new TaxEngine(...),
  new Clock(...),
  new UuidGen(...),
  ...
)
```

测试里重复上述长构造 → 难读且脆。

### 正例

```text
const order = aPaidOrder().withItem('SKU-1', 2).build()
expect(checkout(order)).toBePaid()
```

## 与上游 `tdd` 的关系

| 来源 | 服从 |
|------|------|
| 上游 `tdd`：好测试 / seams / 反模式 / red-before-green | **仍服从** |
| 上游 `tdd`：Refactoring is not part of the loop | **不服从**（规则层覆盖；以本技能 RGR 为准） |
| 本技能：收口行 / 软预算 / 夹具模式 | **服从** |

## 非目标

- 不替代 `tdd` / `implement`  
- 不加入 pinned 斜杠清单  
- 不把构造个数做成 fatal  
- 不强制某一语言的 DI 容器  
