# 人读摘要: tdd-readability-hardening

> **受众**：人类审阅者。行为权威仍在 specs / contract / tasks。

## 一句话问题

TDD 循环被写成「绿了就走、不做 Refactor」，导致构造堆砌、可读性差——要在不改上游 `tdd` 文件的前提下把 Refactor 拉回每一切片并变成可核门禁。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 规则层覆盖 no-refactor，不改上游技能字节 | 守快照纪律，又消指令冲突 |
| D2 | 台账 Refactor 收口行 = G3 fatal 形状 | 空话假完成可被脚本抓 |
| D3 | companion `tdd-readability` 非 pinned | 细则可引用，不扩大斜杠安装面 |
| D4 | 构造/Builder 仅 advisory | 避免风格审判挡门禁 |

## 不做

- 改上游 `tdd` 字节；pinned；构造 fatal；回溯；新阶段；强制 DI 框架

## 验收一句话

活动 change 实现票完成后，`verify.py refactor-log` 与 `skill-count`（33=24+5+4）均 PASS，且 `skills` 基线显示上游 `tdd` 未改。

## 任务依赖概览

```text
T01 规则层/词汇表 → T02 companion
                 → T03 verify+命令表+检查项
                 → T04 口径/allowlist/record-skills
                 → T05 副本同步（授权）→ T06 归档
```
