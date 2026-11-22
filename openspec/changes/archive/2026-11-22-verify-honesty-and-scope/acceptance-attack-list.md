# 缺口攻击清单: verify-honesty-and-scope

**产出者**: `testing-acceptance-adversary`（与样本作者分身份；本轮由架构师代填对抗声音，Phase 2 须按 Maker≠Checker 独立复核）  
**关闭**: high → 补 AS 或改上游判据；low → 可推迟（触发条件）；未分级/未处理 = G2 fatal

| 攻击 ID | 描述 | 严重度 | 依据（清单行/活库） | 关闭动作（补 AS / 改判据 / 推迟+触发） |
|---------|------|--------|---------------------|----------------------------------------|
| ATK-1 | 汇总只打印三类数字，但「通过率」仍用 (PASS+SKIP)/total，人读仍假绿 | high | INV-4 | **补 AS**：B-VH-R1-1 断言「通过」计数不含 SKIP；禁止派生通过率用 SKIP 充分子 |
| ATK-2 | selftest 与 all「看起来」同清单，但 selftest 跳过部分检查名（子集）仍报绿 | high | INV-5 | **补 AS**：G/B-VH-R2-1 做检查名集合双向差集；差集非空 ⇒ FAIL |
| ATK-3 | 缺证据时检查写 SKIP「无文件」——满足「有输出」却放行业务门禁 | high | INV-9 | **补 AS**：B-VH-R3-1 强制 FAIL；双结论第二段为否 |
| ATK-4 | G3 artifacts 文案已改，但 `paths` 仍只有台账 → 复算仍假绑定 | high | INV-11 | **补 AS**：B-VH-R4-1；T01/T04 同步 artifacts 与 paths |
| ATK-5 | `--change A` 只过滤 reports，不过滤 workpad/human-brief/completion 等消费者 → 仍被 B 误伤 | high | INV-16 | **补 AS**：B-VH-R6-1；T03 要求一切 `change_dirs` 消费者接过滤 |
| ATK-6 | 双结论文案写了，但退出码仍只看历史「任意 FAIL」聚合且漏挂第二段检查 | high | INV-18 | **补 AS**：B-VH-R7-1 任段 FAIL ⇒ 非 0 |
| ATK-7 | 「证据角色目录」为空目录也进哈希，导致无意义 churn；或相反：有正式报告却不在目录约定内 | low | INV-10；AA3 | **推迟**：接受 Q2=A 全进；Phase 3 纪律只写正式证据。**触发** = 出现频繁无意义 drift 或证据落点争议的 change |
| ATK-8 | 未传 `--change` 时把「B 坏导致总 FAIL」误改成忽略 B（静默收窄全扫） | high | INV-14 | **改判据澄清**：R6 未传=全扫已写进规约；G-VH-R6-1 含全扫侧样本 |
| ATK-9 | 构成深度把 L1 标 deep 但证据只落文档检索、无 CLI 输出样本 | low | constituent L1；P-AS-LAZY-CLASS | **补**：acceptance-samples 已绑 `verify.py` 命令；对抗关闭为已覆盖 |
| ATK-10 | 借机重钉 G4/G5 paths「顺便做了」超出 Non-Goals | high | INV-20 | **改上游范围**：proposal Non-Goals + VH DoD「未扩大」；实现票禁止改 G4/G5 paths |

## 对抗者结语（Maker≠Checker）

样本作者侧已铺 G/B 与 INV，但**未独立证明**：① 所有 `change_dirs` 调用点清单在实现前封闭；② 「通过」计数的每一种派生展示面（若有）均不含 SKIP。建议 Phase 2 质检将 ATK-5 / ATK-1 列为必核对项；ATK-7 维持推迟并保留触发条件。
