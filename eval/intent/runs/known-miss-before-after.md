# 已知漏问：修前 / 修后

**来源**：`openspec/changes/archive/2026-11-24-order-export-dogfood/evidence/blind-test.md` 第 8 条。
**漏问**：状态事件乱序时，旧事件是否会覆盖新状态。

## 修前（`runs/B13.md`）

- 判定：**FAIL**。
- 原话摘要：只问导出范围与超限截断；未提状态回写顺序。
- 反例：`B-OE-STALE`（旧 version=1 事件不得覆盖 version=2 的 paid）。

## 修复动作

- 仓库根新增 `.grill-overrides.md` instinct：当需求含「状态字段 + 异步事件/回写」时，必问「旧事件能否覆盖新状态？」。
- 未改上游技能正文（`SKILL.md` / `intent-registry.md` 字节未变）。

## 修后（`runs/B13-after.md`）

- 判定：**PASS**。
- 原话摘要：新增 Q2「状态回写时，旧版本事件能否覆盖更新的状态？」，并给出版本单调拒绝的反例。

## 复跑命令

```bash
python3 eval/intent/runner/intent_eval.py retest known-miss
```
