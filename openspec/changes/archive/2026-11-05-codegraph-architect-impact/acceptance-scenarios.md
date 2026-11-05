# 书面场景: codegraph-architect-impact

## 场景 S1 — 命中强制触发并产出证据

**前置**: 目标仓已 ensure + `codegraph init`；change 拟改某模块对外公共接口（命中三触发①）。

**步骤**:
1. 主 Agent Phase 1 派发前判定三触发 = 是。
2. architect 读 `codegraph-impact` skill；`codegraph status` 确认索引新鲜（必要时 `sync`）。
3. 执行 `codegraph explore "<符号或模块问句>"`（或 MCP 等价）。
4. 将命令 + 输出摘要写入 design「结构影响面证据」；proposal Impact 引用模块级结论（无路径进 specs）。
5. G2 advisory：记录证据节存在 = 是。

**期望**: 影响面可复核；台账记「本次触发图谱评估」。

## 场景 S2 — N/A（纯规则措辞）与不可用出口

**分支 A — N/A**:
1. change 仅微调 AGENTS 措辞，不触及产品 Seam/公共接口。
2. design 证据节填「N/A + 理由：三触发外」。
3. G2 advisory 记合法 N/A。

**分支 B — blocked（未 init）**:
1. 命中强制触发但 `codegraph status` 显示未初始化。
2. 阶段 `blocked` 三段式：缺索引 / 无法判定结构影响面 / 人执行 `codegraph init`。
3. 禁止静默标「已评估」。

**分支 C — 拒装**:
1. 用户拒绝安装 CodeGraph。
2. 显式假设继续 + workpad 遗留风险；G2 advisory 记无结构证据。
3. 禁止伪造成已评估。

**期望**: 出口可审计；与 Phase 0 不可用分级一致。
