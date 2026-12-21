# ADR-0001：HITL 硬门禁 —— fail closed

- **状态**：已采纳（2026-12-21）
- **Change**：`hitl-hard-gate`
- **决策者**：engineering-software-architect

## 背景

HITL 此前只是文档纪律：决策记录 0 条、`mode: unconfigured`、`gate.ok: true`，
change 照样能推进与发布；`verify.py decision` 也只是 advisory。

## 决策

1. **未初始化即阻断**：活动 change 的决策门禁未初始化时，该阶段全部必需类型视为缺失。
2. **判定只在命令入口**：`osw state advance` / `osw run` / `osw ship` 调用统一的
   `require_decisions_ok`；库层 `advance()` 不内置门禁，避免夹具与批量迁移被误伤。
3. **`--force` 不跳过决策门禁**：只跳过阶段顺序检查。
4. **发布前判定先于写入**：被拒时不得留下 `MANIFEST.json`。
5. **`verify.py decision` 升 FAIL**；归档 change 豁免。
6. **`osw new` 自动初始化**：新 change 一开始就是已配置状态。

## 理由

- 用户明确要求：强制门禁，不要做默认 unconfigured 保持不阻断。
- 门禁不可绕过是 HITL 的全部意义；任何默认放行都会让它变成橡皮章。
- 单一判定点避免多处实现漂移。

## 后果

- 正面：门禁真实生效；可诊断；防篡改。
- 负面：既有活动 change 立刻变红，必须补齐真实决策。
- 边界：只能证明「有记录且未被篡改」，不能证明「用户真的说过」。

## Revisit Triggers（重访触发）

- 迁移成本不可接受时重评 opt-in 配置。
- 出现宿主 UI 证据通道时补充 attestation 校验。
