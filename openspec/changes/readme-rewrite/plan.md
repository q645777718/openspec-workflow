# Plan: README 重写为个人 harness 入口（P5）

## Definition of Done（每条必须可判定）

| id | Given | When | Then | 验证命令 |
|----|-------|------|------|----------|
| D1 | 打开 README | 看前 60 行 | 含「个人开发者 harness」定位、5 条命令表、2 个人工卡点 | `grep -c "人工卡点" README.md >= 1` |
| D2 | 原 README | 任何读者 | 完整内容可在 `docs/legacy-README.md` 找到 | `diff <(git show HEAD:README.md) docs/legacy-README.md` 为空 |
| D3 | 新 README | 引用工具链 | 提及 osw 全部 9 个子命令中的 new/next/run/check/verify/review/state/ship/learn | `for c in new next run check verify review state ship learn; do grep -q "osw $c\|osw.py $c" README.md \|\| exit 1; done` |
| D4 | 仓库其余部分 | README 重写后 | verify all 与 pytest 不回归 | `verify all exit==0 && pytest 732 passed` |

## 反向用例（由验收方写，开发方不看）

| id | 场景 | 期望 |
|----|------|------|
| N1 | 新 README 丢失原 README 内容 | legacy 文件缺失/不一致 ⇒ D2 红 |
| N2 | 新 README 只写了部分子命令 | 缺任一子命令 ⇒ D3 红 |

## 非功能

- 性能：不适用（纯文档）
- 兼容性：原链接（Gitee）仍指向仓库根 README
- 可观测性：不适用

## 任务分解

- [ ] T1 `git show HEAD:README.md > docs/legacy-README.md`
- [ ] T2 重写 README.md（定位/命令表/卡点/上手路径/链接 legacy）
- [ ] T3 跑 D1–D3 判据 + 全量回归

## 验收命令

```bash
.venv/bin/python scripts/osw.py check --profile fast
```
