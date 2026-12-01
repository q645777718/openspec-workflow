# 人读摘要: trusted-evidence-and-reuse-precision

## 一句话问题

三个“看起来在管、实际能绕过”的门禁：查询证据可整段编造、change 能自称旧 change 关掉强制能力、同名方法声明被当成复用。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 信任来自执行层签名记录，不是分析 JSON 字段 | 分析文件可编辑，字段齐全不构成证据 |
| D2 | legacy 例外只由仓库级签名登记授权 | 防自我授权，可按 change/工作区/能力子集绑定 |
| D3 | 引用证据先识别声明，再看真实调用/注入/继承/组合 | 声明、注释、字符串不是复用 |
| D4 | 三个真实入口共用同一校验 | 防止只修底层函数、入口仍可绕过 |

## 不做

- 不删除 legacy 支持，只更换授权来源。
- 不修改归档原件、冻结契约或 A01–A12。
- 不用 Mock/自述冒充真实查询或真实用户审批。
- 不宣称同机同权限读取密钥的剩余风险已被密码学消除。

## 验收一句话

三个反向样本（伪造 NEW、自声明 legacy、同名声明）全部被拒；三个合法正向样本（真实两策略查询、登记内 legacy、真实组件调用）通过；定向与全量回归有命令和退出码。

## 任务依赖概览

```text
T01 → T02 → T03 → T04 → T05 → T06
```

## 补充验收（2026-12-01）

- FH10 CodeGraph 真实消费、FH12 OS 级 SIGKILL 恢复：PASS（有原始输出）。
- 18 项 errors：**CLOSED** —— 17 项是测试夹具（只在 bootstrap 内 mock 宿主，后续请求被宿主绑定阻止），1 项是 Linux bwrap 未实现却声明 `enforced`；0 项产品门禁缺陷。修复后全量 539 / 0 errors / 0 failures / 6 skip（普通与 `CI=1` 一致；裸 ZIP 0 failures / 11 skip），并保留宿主切换 BLOCKED 的反向样本。详见 `evidence/eighteen-errors-closure.md`。
- FH07 真实 L3 决策、FH11 ZCode 真实弹窗：**PASS**（`dec-1759baa6fe614e6a`，native-tool/H3，用户选择“接受”，重放/跨 Run/错误 challenge 均拒绝；identity_verified=false）。FH09 A–I 访谈与 FH11 多宿主仍 NOT_EVALUATED；A01–A12 原文缺失维持 NE。
- Docker、真实模型：NOT_EVALUATED（未安装/未配置）；sandbox：真实 enforcement 未达 `VERIFIED` → `NOT_EVALUATED`（skip），Linux+bwrap 同样 skip；Cline Runtime 25/25 PASS。
- **门禁状态**：本轮更新了 G2 的 `human-brief.md` 与 G3 的 `evidence/**`，旧 `pass` 按 drift 失效；`verify.py all` = 41 PASS / 2 FAIL（workpad drift、requirement-ledger NE）/ 2 SKIP。归档前需重过 G2、G3，并对 sandbox.py/测试改动重过 G4。
