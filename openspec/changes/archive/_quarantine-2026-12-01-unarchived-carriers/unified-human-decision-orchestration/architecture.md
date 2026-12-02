# Architecture: unified-human-decision-orchestration

## 上下文

六阶段控制器、专家执行入口、Cline 运行时与恢复入口都需要在「核心人工决策」处暂停，并等待真实用户响应。宿主各异（ZCode/Cursor/Claude Code/Codex/Cline/终端），且 Python 子进程不能打开宿主 UI。

## 组件与边界

| 组件 | 职责 | 边界 |
|------|------|------|
| Policy Engine | 类型 + 上下文 → L1/L2/L3 | 不接触宿主 |
| Broker | 请求生命周期、去重、合并、排序 | 不判断 UI |
| SPI/Registry | 宿主适配器协议与路由 | 核心不引用具体宿主 |
| Capability Probe | 真实能力探测 | 不虚构工具 |
| State Machine | 合法迁移 | 终态不可逆 |
| Evidence Store | 签名 + 哈希链 | 不是业务状态源 |
| Resume | 待审批保留/重呈现 | 不自动批准 |
| Gate | fail-closed 检查 | 三入口共用 |

## 数据流

专家 → 判级 → 请求落盘 → 适配器信封 → 宿主原生交互 → 真实响应写回 → 校验（challenge/信任/适配器/哈希/过期）→ 门禁重算 → 恢复。

## 失败模式

| 失败 | 结果 |
|------|------|
| 宿主不弹窗 | 状态停留 PRESENTED；门禁阻塞 |
| 无响应 | 不得视为同意 |
| 篡改/截断 | 证据校验失败 |
| 哈希漂移 | 旧批准 INVALIDATED |
| 宿主切换 | 重呈现；H0 阻塞；不提权 |
| 证据存储损坏 | 门禁 fail-closed |

## 安全

- 信任来源分级；L3 只接受 host-native/host-mediated/terminal 或已验证身份。
- challenge 回显 + 适配器一致 + host-session（宿主来源）。
- 同机 Agent 边界登记：需要 OS 权限分离/宿主签名才能密码学防伪。


## 质量属性 / QAS

| QAS | 刺激 | 响应 | 度量 | 机制 | fitness check |
|-----|------|------|------|------|---------------|
| QAS-1 未授权不推进 | 决策 pending，任务尝试派发 | 拒绝并保持阻塞 | worker 调用次数 = 0；退出码 2 | Decision Gate fail-closed | `python3 -m unittest tests.test_decision_wiring.DecisionWiringTests.test_pending_decision_stops_before_worker` |
| QAS-2 审批可审计 | 任一决策响应 | 记录可复算 | `decision_ctl verify` verified=true | 签名 + 哈希链 | `python3 scripts/decision_ctl.py verify --change-dir <dir>` |
| QAS-3 跨宿主可用 | 宿主切换 | 重呈现但不自动批准 | pending 保留；无 response | ResumePlanner | `test_pending_is_preserved_and_rehosted` |
