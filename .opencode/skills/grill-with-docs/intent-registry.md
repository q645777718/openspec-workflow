# Align Intent Registry（Phase 0）

`grill-with-docs` 在 **Intent Pre-Pass** 与 **负向检查** 时使用本表。  
分类靠语义相似度匹配 trigger 示例，**不在运行时做 token/Jaccard 计分**。

若项目根存在 `.grill-overrides.md`，在查本表 **之前** 先读纠错 instinct（见 `SKILL.md` Step 0.5）。

## Intent Buckets

| Bucket | 意图 | 典型触发（中/英） | Must NOT 误判为 | 下一步 |
|--------|------|-------------------|-----------------|--------|
| `problem-discovery` | 痛点/机会尚不清，或干系人给的是方案而非问题 | 「用户抱怨…」「应该有个…」「参考竞品做…」 | `ready-to-propose` | grilling：挖问题陈述、证据、谁/频率/代价 |
| `solution-request` | 已给具体方案/技术选型，底层问题未验证 | 「加个 API」「用 Redis」「WebSocket 推实时」 | `hard-decision`（未验证需求前） | grilling：方案→问题回溯（先找问题，不要先跳到方案） |
| `scope-boundary` | 范围、非目标、版本切分 | 「V1 不做…」「只改模块 A」「别动目录 X」 | 默默扩大范围后继续问细节 | 写入 CONTEXT Non-Goals / 范围决策 |
| `hard-decision` | 难回退、需 ADR 的架构/产品决策 | 「选 A 还是 B 架构」「数据模型定稿」「兼容旧协议吗」 | 在 Phase 0 写 spec 或碰代码 | ADR + grilling |
| `resume-change` | 继续已有 change，非从零对齐 | 「继续上次…」「openspec/changes/…」「QC 没过那个」 | `problem-discovery` 从零 grill | 读 change 产物，只对 drift/缺口 grill |
| `ungrillable` | 靠谈话无法收敛，需观感/性能/实物 | 「按钮放左还是右」「这个交互什么感觉」「要快多少 ms 才够」 | 反复改写问法硬聊 | → `prototype` 或 `blocked` 三段式 brief |
| `ready-to-propose` | frontier 已空、共同理解达成 | （内部状态，非用户字面触发） | 用户未确认就进 Phase 1 | 结束 Phase 0，等用户确认 |

## Must NOT 反例（False-positive traps）

| 用户输入（示例） | 勿判为 | 应判为 | 原因 |
|------------------|--------|--------|------|
| 「参考竞品做一个 dashboard」 | `ready-to-propose` | `problem-discovery` | 有方案表象，问题未验证 |
| 「用 WebSocket 推设备状态」 | `hard-decision` | `solution-request` | 技术选型先于问题验证 |
| 「按钮放左边还是右边」 | 继续文字 grilling | `ungrillable` | 观感类，需原型或实物 |
| 「按 EXECUTION_PLAN 的 S4-04 执行」 | `problem-discovery` | （**退出 grill** → Phase 3） | 切片已指定，不是 Align |
| 「继续 device-auth 那个 change」 | `problem-discovery` | `resume-change` | 已有对齐产物 |
| 「修复登录 500」 | Phase 0 长访谈 | （**旁路** → `diagnosing-bugs`） | Bug 不是 Align |
| 「先别写代码，帮我对齐需求」 | `implement` 心态 | `problem-discovery` / `scope-boundary` | 显式 Align 意图 |

## Phase 0 六维盲区清单（Intent Pre-Pass 默认检查）

分类前静默核对用户是否考虑过：

- 数据完整性、auth/权限、多租户隔离
- 环境差异（dev/staging/prod）、配置与密钥
- 回滚与兼容、迁移路径
- i18n/时区、空状态与边界输入
- 验证方式（测试/指标/人工验收）
- 成本/时间、对其他模块或系统的副作用

## 与 SDD 旁路的关系

| 信号 | 动作 |
|------|------|
| 明确 bug / 异常 | 停止 Phase 0 → `diagnosing-bugs` |
| 巨大、多会话、方向不清 | 建议 `wayfinder`，说明原因 |
| 架构债扫描 | `improve-codebase-architecture` → 再 Phase 0 |
| 用户「直接写代码 / 跳过对齐」 | SDD 主 Agent 警告门禁；仍坚持则记录「用户覆盖」 |

## 纠错 instinct 格式（`.grill-overrides.md`，可选）

项目本地文件，**仅**在用户纠正「意图判错 / 问偏了」时追加：

```markdown
## Instinct: <short-id>
- **When resembles**: "<用户原话或 paraphrase>"
- **Was bucket**: <wrong>
- **Correct bucket**: <right>
- **Notes**: <一句话>
```

普通 grill 轮次**不**写 log。不要自动改本 `intent-registry.md`——人工审过后再合并 Must NOT 行。
